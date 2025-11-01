# -*- coding: utf-8 -*-
"""
STT Server - Receives audio via WebSocket and performs Whisper transcription
Sends transcribed text back to client
"""

import torch
import numpy as np
import argparse
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, BitsAndBytesConfig
import asyncio
import websockets
import json


class WhisperSTT:
    def __init__(self, model_id="openai/whisper-large-v3", use_8bit=True, language="tr"):
        """Initialize Whisper model with optional 8-bit quantization"""
        if use_8bit:
            print(f"Loading model '{model_id}' with 8-bit quantization...")
        else:
            print(f"Loading model '{model_id}' (full precision)...")

        self.torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.use_8bit = use_8bit
        self.model_id = model_id
        self.language = language

        # Load model
        if use_8bit:
            # Setup quantization config
            quantization_config = BitsAndBytesConfig(load_in_8bit=True)

            self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
                model_id,
                quantization_config=quantization_config,
                device_map="auto",
                low_cpu_mem_usage=True,
            )
        else:
            # Load without quantization
            self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
                model_id,
                torch_dtype=self.torch_dtype,
                device_map="auto",
                low_cpu_mem_usage=True,
            )

        self.processor = AutoProcessor.from_pretrained(model_id)

        # Get model's max context length
        # Whisper models have max_length config for decoder
        if hasattr(self.model.config, 'max_length'):
            self.max_tokens = self.model.config.max_length
        elif hasattr(self.model.config, 'max_target_positions'):
            self.max_tokens = self.model.config.max_target_positions
        else:
            # Fallback: Whisper default is 448 tokens
            self.max_tokens = 448

        # Reserve space for decoder_input_ids (typically 4-10 tokens for language/task tokens)
        # Safe margin: reduce by 10 tokens to avoid exceeding max_target_positions
        self.max_tokens = max(128, self.max_tokens - 10)

        print(f"Model loaded successfully")
        print(f"Model: {model_id}")
        print(f"Language: {self.language}")
        print(f"Using 8-bit quantization: {'Yes' if use_8bit else 'No'}")
        print(f"Device: {self.device}")
        print(f"Torch dtype: {self.torch_dtype}")
        print(f"Max output tokens: {self.max_tokens}")
        print(f"Device map: {self.model.hf_device_map}")

    def transcribe(self, audio_data):
        """Transcribe audio data to text using model.generate() - no FFmpeg needed"""
        try:
            # Process audio input
            inputs = self.processor(
                audio_data,
                sampling_rate=16000,
                return_tensors="pt"
            )

            # Move to device and convert to correct dtype
            input_features = inputs.input_features.to(self.device)
            if self.torch_dtype == torch.float16:
                input_features = input_features.half()

            # Generate transcription
            with torch.no_grad():
                # Check if model supports language parameter (Whisper models do)
                generate_kwargs = {
                    "max_new_tokens": self.max_tokens,
                }

                # Add language and task if it's a Whisper model
                if "whisper" in self.model_id.lower():
                    generate_kwargs["language"] = self.language
                    generate_kwargs["task"] = "transcribe"

                predicted_ids = self.model.generate(
                    input_features,
                    **generate_kwargs
                )

            # Decode
            transcription = self.processor.batch_decode(
                predicted_ids,
                skip_special_tokens=True
            )

            return transcription[0].strip()

        except Exception as e:
            print(f"[SERVER] Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return ""


class WebSocketServer:
    def __init__(self, host, port, stt_model):
        self.host = host
        self.port = port
        self.stt_model = stt_model
        self.clients = set()

    async def handler(self, websocket):
        """Handle WebSocket connections"""
        client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        print(f"[SERVER] Client connected: {client_id}")
        self.clients.add(websocket)

        try:
            async for message in websocket:
                try:
                    # Parse JSON message
                    data = json.loads(message)

                    if data.get("type") == "audio":
                        # Extract audio data
                        audio_list = data.get("data", [])
                        sample_rate = data.get("sample_rate", 16000)

                        if not audio_list:
                            print(f"[SERVER] Received empty audio from {client_id}")
                            continue

                        # Convert list back to numpy array
                        audio_np = np.array(audio_list, dtype=np.float32)

                        print(f"[SERVER] Received audio from {client_id}: {len(audio_np)} samples, {len(audio_np)/sample_rate:.2f}s")

                        # Check audio energy
                        energy = np.abs(audio_np).mean()
                        print(f"[SERVER] Audio energy: {energy:.4f}")

                        if energy > 0.001:
                            # Transcribe
                            print(f"[SERVER] Transcribing...")
                            text = self.stt_model.transcribe(audio_np)

                            if text:
                                print(f"[SERVER] Transcription: '{text}'")

                                # Send transcription back to client
                                response = {
                                    "type": "transcription",
                                    "text": text
                                }
                                await websocket.send(json.dumps(response))
                                print(f"[SERVER] Sent transcription to {client_id}")
                            else:
                                print(f"[SERVER] No speech detected")
                                response = {
                                    "type": "transcription",
                                    "text": ""
                                }
                                await websocket.send(json.dumps(response))
                        else:
                            print(f"[SERVER] Audio too quiet, skipping transcription")

                    else:
                        print(f"[SERVER] Unknown message type: {data.get('type')}")

                except json.JSONDecodeError:
                    print(f"[SERVER] Invalid JSON from {client_id}")
                    error_response = {
                        "type": "error",
                        "message": "Invalid JSON format"
                    }
                    await websocket.send(json.dumps(error_response))

                except Exception as e:
                    print(f"[SERVER] Error processing message from {client_id}: {e}")
                    import traceback
                    traceback.print_exc()

                    error_response = {
                        "type": "error",
                        "message": str(e)
                    }
                    await websocket.send(json.dumps(error_response))

        except websockets.exceptions.ConnectionClosed:
            print(f"[SERVER] Client disconnected: {client_id}")
        except Exception as e:
            print(f"[SERVER] Handler error for {client_id}: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.clients.discard(websocket)
            print(f"[SERVER] Client removed: {client_id}")

    async def start(self):
        """Start WebSocket server"""
        print(f"\n[SERVER] Starting WebSocket server on {self.host}:{self.port}...")

        # Configure ping-pong settings and message size
        async with websockets.serve(
            self.handler,
            self.host,
            self.port,
            ping_interval=20,    # Send ping every 20 seconds
            ping_timeout=60,     # Wait 60 seconds for pong
            max_size=10 * 1024 * 1024  # 10 MB max message size (default is 1MB)
        ):
            print(f"[SERVER] Server started successfully!")
            print(f"[SERVER] Listening on ws://{self.host}:{self.port}")
            print(f"[SERVER] Ping-pong enabled (interval=20s, timeout=60s)")
            print(f"[SERVER] Max message size: 10 MB")
            print(f"[SERVER] Waiting for clients...")
            print("=" * 60)

            # Run forever
            await asyncio.Future()  # run forever


def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="STT Server - Whisper transcription service",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python server.py                           # Run with default settings
  python server.py --8bit                    # Run with 8-bit quantization (explicit)
  python server.py --no-8bit                 # Run with full precision
  python server.py --host 0.0.0.0 --port 8765  # Custom host and port
        """
    )
    parser.add_argument(
        '--8bit',
        dest='use_8bit',
        action='store_true',
        default=True,
        help='Use 8-bit quantization (default, saves VRAM)'
    )
    parser.add_argument(
        '--no-8bit',
        dest='use_8bit',
        action='store_false',
        help='Disable 8-bit quantization (use full precision)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='openai/whisper-large-v3',
        help='Model ID from HuggingFace (default: openai/whisper-large-v3). Examples: openai/whisper-medium, openai/whisper-large-v2'
    )
    parser.add_argument(
        '--language',
        type=str,
        default='tr',
        help='Language code for transcription (default: tr for Turkish). Examples: en, de, fr'
    )
    parser.add_argument(
        '--host',
        type=str,
        default='localhost',
        help='Server host (default: localhost, use 0.0.0.0 for all interfaces)'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=8765,
        help='Server port (default: 8765)'
    )

    args = parser.parse_args()

    print("=" * 60)
    print("STT Server - Whisper Transcription Service")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Model: {args.model}")
    print(f"  Language: {args.language}")
    print(f"  8-bit Quantization: {'Enabled' if args.use_8bit else 'Disabled'}")
    print(f"  Host: {args.host}")
    print(f"  Port: {args.port}")
    print("=" * 60)

    try:
        # Initialize Whisper model
        stt = WhisperSTT(
            model_id=args.model,
            use_8bit=args.use_8bit,
            language=args.language
        )

        # Initialize WebSocket server
        server = WebSocketServer(args.host, args.port, stt)

        # Start server
        asyncio.run(server.start())

    except KeyboardInterrupt:
        print("\n\nStopping server...")
        print("Server closed.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
