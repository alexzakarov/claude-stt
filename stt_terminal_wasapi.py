# -*- coding: utf-8 -*-
"""
Real-time Speech-to-Text Terminal Input (Push-to-Talk) - WASAPI Version
Uses sounddevice instead of PyAudio to avoid exclusive mode issues
"""

import torch
import sounddevice as sd
import numpy as np
import threading
import queue
import time
import argparse
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline, BitsAndBytesConfig
import pyautogui
import keyboard
import sys
from scipy import signal
import pyperclip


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
            print(f"Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return ""


class AudioRecorder:
    def __init__(self, sample_rate=16000, chunk_duration=10):
        """Initialize audio recorder with double-tap toggle using sounddevice"""
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration  # Duration in seconds for each chunk
        self.is_recording = False
        self.is_space_pressed = False
        self.audio_queue = queue.Queue()
        self.chunk_queue = queue.Queue()  # Queue for completed chunks ready for transcription
        self.stream = None
        self.device_idx = None
        self.callback_count = 0
        self.use_callback_mode = True  # Try callback first, fallback to blocking

        # Double-tap detection
        self.last_space_time = 0
        self.double_tap_threshold = 0.3  # 300ms for double-tap
        self.recording_active = False

        # Streaming chunking
        self.last_chunk_time = 0
        self.chunk_processor_thread = None
        self.stop_chunk_processor = False

        # Setup keyboard listener
        keyboard.on_press_key("space", self._on_space_press)

    def _on_space_press(self, event):
        """Called when space key is pressed - detect double-tap"""
        current_time = time.time()
        time_since_last = current_time - self.last_space_time

        # Check if this is a double-tap
        if time_since_last < self.double_tap_threshold:
            # Double-tap detected!
            if not self.recording_active:
                # Start recording
                self.recording_active = True
                self.is_space_pressed = True
                self.last_chunk_time = time.time()

                # Clear queues for fresh recording
                while not self.audio_queue.empty():
                    try:
                        self.audio_queue.get_nowait()
                    except queue.Empty:
                        break
                while not self.chunk_queue.empty():
                    try:
                        self.chunk_queue.get_nowait()
                    except queue.Empty:
                        break

                # Start chunk processor thread
                self.stop_chunk_processor = False
                self.chunk_processor_thread = threading.Thread(target=self._process_chunks_continuously, daemon=True)
                self.chunk_processor_thread.start()

                print("\n[RECORDING] Double-tap detected - streaming recording started...")
            else:
                # Stop recording
                self.recording_active = False
                self.is_space_pressed = False
                self.stop_chunk_processor = True
                print("[STOPPED] Double-tap detected - processing final audio...")

            # Reset timer to prevent triple-tap issues
            self.last_space_time = 0
        else:
            # Single tap - just update timer
            self.last_space_time = current_time

    def _process_chunks_continuously(self):
        """Background thread to process audio chunks every chunk_duration seconds"""
        print(f"[CHUNK-PROCESSOR] Started (processing every {self.chunk_duration}s)")

        while not self.stop_chunk_processor and self.recording_active:
            current_time = time.time()
            time_since_last_chunk = current_time - self.last_chunk_time

            # Check if it's time to process a chunk
            if time_since_last_chunk >= self.chunk_duration:
                # Collect audio from queue
                audio_data = []
                temp_queue = []

                # Get all audio from queue
                while not self.audio_queue.empty():
                    try:
                        chunk = self.audio_queue.get_nowait()
                        audio_data.append(chunk)
                    except queue.Empty:
                        break

                if audio_data:
                    # Put completed chunk in chunk_queue for transcription
                    combined_audio = np.concatenate(audio_data, axis=0).flatten()
                    self.chunk_queue.put(combined_audio)
                    print(f"[CHUNK-PROCESSOR] New chunk ready ({len(combined_audio)} samples, {len(combined_audio)/self.sample_rate:.1f}s)")

                self.last_chunk_time = current_time

            time.sleep(0.5)  # Check every 500ms

        # Process any remaining audio when stopped
        audio_data = []
        while not self.audio_queue.empty():
            try:
                chunk = self.audio_queue.get_nowait()
                audio_data.append(chunk)
            except queue.Empty:
                break

        if audio_data:
            combined_audio = np.concatenate(audio_data, axis=0).flatten()
            self.chunk_queue.put(combined_audio)
            print(f"[CHUNK-PROCESSOR] Final chunk ready ({len(combined_audio)} samples, {len(combined_audio)/self.sample_rate:.1f}s)")

        print("[CHUNK-PROCESSOR] Stopped")

    def _process_audio_chunk(self, audio_np):
        """Process a single audio chunk - resample and normalize"""
        try:
            if len(audio_np) == 0:
                return None

            # Ensure float32
            audio_np = audio_np.astype(np.float32)

            # Check for NaN or inf values
            if np.isnan(audio_np).any():
                audio_np = np.nan_to_num(audio_np, nan=0.0)
            if np.isinf(audio_np).any():
                audio_np = np.nan_to_num(audio_np, posinf=0.0, neginf=0.0)

            # Detect if audio is not normalized (values > 1.0 or < -1.0)
            if np.abs(audio_np).max() > 1.0:
                # Normalize to [-1.0, 1.0]
                audio_np = np.clip(audio_np, -1e6, 1e6)
                max_abs = np.max(np.abs(audio_np))
                if max_abs > 0:
                    audio_np = audio_np / max_abs

            # Resample to 16kHz if needed (Whisper requires 16kHz)
            if self.sample_rate != 16000:
                num_samples = int(len(audio_np) * 16000 / self.sample_rate)
                audio_np = signal.resample(audio_np, num_samples)

                # Check for NaN after resampling
                if np.isnan(audio_np).any():
                    audio_np = np.nan_to_num(audio_np, nan=0.0)
                if np.isinf(audio_np).any():
                    audio_np = np.nan_to_num(audio_np, posinf=0.0, neginf=0.0)

            return audio_np.astype(np.float32)

        except Exception as e:
            print(f"[ERROR] Failed to process audio chunk: {e}")
            return None

    def start(self):
        """Start audio stream using sounddevice"""
        print("\nSearching for audio input devices...")

        # List all devices and host APIs
        devices = sd.query_devices()
        host_apis = sd.query_hostapis()

        print(f"\nAvailable host APIs:")
        for i, api in enumerate(host_apis):
            print(f"  [{i}] {api['name']}")

        # Get all input devices with their host API info
        input_devices = []
        for i, d in enumerate(devices):
            if d['max_input_channels'] > 0:
                host_api = host_apis[d['hostapi']]
                input_devices.append((i, d, host_api))

        if not input_devices:
            raise RuntimeError("No audio input devices found!")

        print(f"\nFound {len(input_devices)} input devices:")
        for idx, info, host_api in input_devices:
            print(f"  [{idx}] {info['name']} - API: {host_api['name']}")

        # Prioritize devices: Physical mics > Loopback/Remote > by API
        def device_priority(device_tuple):
            idx, info, host_api = device_tuple
            api_name = host_api['name'].upper()
            device_name = info['name'].lower()

            # Detect device type
            is_rdp = any(keyword in device_name for keyword in ['remote audio', 'remote desktop', 'rdp', 'terminal services'])
            is_loopback = any(keyword in device_name for keyword in ['stereo', 'karışım', 'mix', 'loopback', 'what u hear'])
            is_line_in = 'line' in device_name or 'hat' in device_name
            is_mic = 'mic' in device_name or 'mikrofon' in device_name
            is_bluetooth = 'bluetooth' in device_name or 'airpods' in device_name or 'kulaklık' in device_name

            # Priority order (lower = better):
            # 0. RDP Remote Audio (highest priority when using RDP)
            # 1. Physical microphones (0-9)
            # 2. Bluetooth/Remote audio (10-19)
            # 3. Loopback/Stereo Mix (20-29)
            # 4. Line-in (30-39)
            # 5. Unknown (40-49)

            base_priority = 40  # Unknown
            if is_rdp:
                base_priority = -10  # RDP Remote Audio (HIGHEST priority)
            elif is_mic:
                base_priority = 0  # Microphone
            elif is_bluetooth:
                base_priority = 10  # Bluetooth/Remote
            elif is_loopback:
                base_priority = 20  # Loopback
            elif is_line_in:
                base_priority = 30  # Line-in

            # Add API sub-priority (within same device type)
            if 'WASAPI' in api_name:
                api_priority = 0
            elif 'MME' in api_name:
                api_priority = 1
            elif 'DIRECTSOUND' in api_name:
                api_priority = 2
            elif 'WDM' in api_name or 'KS' in api_name:
                api_priority = 3  # WDM-KS last (only supports callback)
            else:
                api_priority = 5

            return base_priority + (api_priority * 0.1)

        # Sort by priority
        input_devices.sort(key=device_priority)

        print("\nDevice priority order:")
        print("  0. RDP Remote Audio (if using Remote Desktop) [HIGHEST]")
        print("  1. Physical microphones")
        print("  2. Bluetooth/Remote audio devices")
        print("  3. Loopback/Stereo Mix (system audio)")
        print("  4. Line-in")
        print("  Within each type: WASAPI > MME > DirectSound > WDM-KS")
        print("\nTrying devices...")

        # Try each device - test if it works before committing
        for device_idx, device_info, host_api in input_devices:
            try:
                # Detect device type for display
                device_name = device_info['name'].lower()
                if any(kw in device_name for kw in ['remote audio', 'remote desktop', 'rdp', 'terminal services']):
                    device_type = "[RDP] Remote Audio"
                elif 'mic' in device_name or 'mikrofon' in device_name:
                    device_type = "[MIC] Microphone"
                elif 'bluetooth' in device_name or 'airpods' in device_name or 'kulaklık' in device_name:
                    device_type = "[BT] Bluetooth/Remote"
                elif any(kw in device_name for kw in ['stereo', 'karışım', 'mix', 'loopback']):
                    device_type = "[LOOP] Loopback/System Audio"
                elif 'line' in device_name or 'hat' in device_name:
                    device_type = "[LINE] Line-in"
                else:
                    device_type = "[UNKNOWN]"

                print(f"\n[{device_idx}] Testing: {device_info['name']}")
                print(f"     Type: {device_type}, API: {host_api['name']}")

                test_sample_rate = int(device_info['default_samplerate'])

                # Test if device works with callback mode
                test_callback_count = [0]  # Use list to modify in callback

                def test_callback(indata, frames, time_info, status):
                    test_callback_count[0] += 1

                try:
                    test_stream = sd.InputStream(
                        samplerate=test_sample_rate,
                        channels=1,
                        device=device_idx,
                        dtype='float32',
                        blocksize=1024,
                        callback=test_callback
                    )
                    test_stream.start()
                    time.sleep(0.5)  # Wait for callbacks
                    test_stream.stop()
                    test_stream.close()

                    if test_callback_count[0] > 0:
                        print(f"  [OK] Device test successful! ({test_callback_count[0]} callbacks)")
                    else:
                        print(f"  [FAIL] No callbacks received during test")
                        continue

                    # If we got here, device works!
                    self.sample_rate = test_sample_rate
                    self.device_idx = device_idx
                    self.is_recording = True

                    print(f"[SUCCESS] Device selected and verified!")
                    print(f"     Device: {device_info['name']}")
                    print(f"     Host API: {host_api['name']}")
                    print(f"     Sample rate: {self.sample_rate} Hz")

                    # Start background recording thread
                    self._recording_thread = threading.Thread(target=self._record_loop, daemon=True)
                    self._recording_thread.start()

                    time.sleep(0.5)
                    print("[THREAD] Recording thread started")
                    return

                except Exception as test_error:
                    print(f"  [FAIL] Device test failed: {test_error}")
                    continue

            except Exception as e:
                print(f"  [FAIL] Error: {e}")
                continue

        raise RuntimeError("Could not find any working audio input device!")

    def _record_loop(self):
        """Background thread to continuously read audio"""
        print("[THREAD] Audio recording thread started")

        if self.use_callback_mode:
            self._record_loop_callback()
        else:
            self._record_loop_blocking()

    def _record_loop_callback(self):
        """Callback-based recording (ONLY method for WDM-KS)"""
        print("[THREAD] Using CALLBACK mode")

        def audio_callback(indata, frames, time_info, status):
            """Callback function called by sounddevice for each audio block"""
            self.callback_count += 1

            if status:
                print(f"[AUDIO] Status: {status}")

            # Always show first few callbacks for debugging
            if self.callback_count <= 5:
                print(f"[CALLBACK] #{self.callback_count} - frames={frames}, space_pressed={self.is_space_pressed}, data_shape={indata.shape}, dtype={indata.dtype}")

            # Only save if space is pressed
            if self.is_space_pressed:
                # Copy data to avoid reference issues
                self.audio_queue.put(indata.copy())
                if self.callback_count % 10 == 0:  # Show every 10th callback
                    print(f"[CALLBACK] Added chunk to queue (queue size: {self.audio_queue.qsize()})")

        try:
            # Open stream with callback - MUST use callback for WDM-KS
            print(f"[THREAD] Opening callback stream on device {self.device_idx} at {self.sample_rate} Hz...")

            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                device=self.device_idx,
                callback=audio_callback,
                blocksize=1024,
                dtype='float32'
            )

            stream.start()
            print("[THREAD] Audio stream opened and started successfully")
            print(f"[THREAD] Stream active: {stream.active}")
            print(f"[THREAD] Stream sample rate: {stream.samplerate}")
            print(f"[THREAD] Stream channels: {stream.channels}")

            # Wait a moment to see if callbacks start
            time.sleep(2.0)

            # Check if callbacks are working
            if self.callback_count == 0:
                print("[THREAD] ERROR: No callbacks received after 2 seconds!")
                print("[THREAD] This device does not support callback mode.")
                stream.stop()
                stream.close()
                return

            print(f"[THREAD] Callbacks working! Received {self.callback_count} callbacks in 2 seconds.")

            # Keep thread alive while recording
            while self.is_recording:
                time.sleep(0.1)  # Sleep 100ms

            stream.stop()
            stream.close()

        except Exception as e:
            print(f"[THREAD] Error in callback mode: {e}")
            import traceback
            traceback.print_exc()

        print(f"[THREAD] Callback recording stopped (total callbacks: {self.callback_count})")

    def _record_loop_blocking(self):
        """Blocking-based recording (fallback method) - using InputStream.read()"""
        print("[THREAD] BLOCKING mode starting...")
        print(f"[THREAD] Device: {self.device_idx}, Sample rate: {self.sample_rate}")

        chunk_count = 0

        try:
            # Open stream once
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                device=self.device_idx,
                dtype='float32',
                blocksize=4410  # 0.1 second at 44100 Hz
            ) as stream:
                print(f"[BLOCKING] Stream opened successfully")

                while self.is_recording:
                    try:
                        # Read from stream (blocking)
                        audio_chunk, overflowed = stream.read(4410)

                        if overflowed:
                            print(f"[BLOCKING] WARNING: Input overflow!")

                        chunk_count += 1

                        # Show first few iterations
                        if chunk_count <= 3:
                            print(f"[BLOCKING] Chunk #{chunk_count}, shape={audio_chunk.shape}, dtype={audio_chunk.dtype}, range=[{audio_chunk.min():.6f}, {audio_chunk.max():.6f}]")

                        # Only save if space is pressed
                        if self.is_space_pressed:
                            self.audio_queue.put(audio_chunk.copy())
                            if chunk_count % 10 == 0:
                                print(f"[BLOCKING] Added chunk to queue (queue size: {self.audio_queue.qsize()})")

                    except Exception as e:
                        if self.is_recording:
                            print(f"[BLOCKING] Error recording chunk: {e}")
                            import traceback
                            traceback.print_exc()
                        break

        except Exception as e:
            print(f"[THREAD] Fatal error opening blocking stream: {e}")
            import traceback
            traceback.print_exc()

        print(f"[THREAD] Blocking recording stopped (total chunks: {chunk_count})")

    def get_audio_chunk(self, timeout=0.5):
        """Get accumulated audio chunk when space is released"""
        audio_data = []

        print(f"DEBUG: Waiting for space release... (queue size: {self.audio_queue.qsize()})")

        # Wait for space to be released
        while self.is_space_pressed:
            try:
                data = self.audio_queue.get(timeout=0.1)
                audio_data.append(data)
            except queue.Empty:
                continue

        # Collect any remaining audio in queue after release
        try:
            while True:
                data = self.audio_queue.get(timeout=timeout)
                audio_data.append(data)
        except queue.Empty:
            pass

        print(f"DEBUG: Collected {len(audio_data)} audio chunks from queue")

        if not audio_data:
            print("DEBUG: No audio data collected - queue was empty")
            return None

        if audio_data:
            try:
                # Concatenate all chunks
                audio_np = np.concatenate(audio_data, axis=0).flatten()
                print(f"DEBUG: Converted to {len(audio_np)} samples at {self.sample_rate} Hz")
                print(f"DEBUG: Audio dtype: {audio_np.dtype}")

                # Check for valid data
                if len(audio_np) == 0:
                    print("DEBUG: Audio array is empty after concatenation")
                    return None

                # Ensure float32 and check range
                audio_np = audio_np.astype(np.float32)

                # Check audio range BEFORE any processing
                audio_min = np.min(audio_np)
                audio_max = np.max(audio_np)
                print(f"DEBUG: Audio range BEFORE processing: min={audio_min:.6f}, max={audio_max:.6f}")

                # Detect if audio is not normalized (values > 1.0 or < -1.0)
                if np.abs(audio_max) > 1.0 or np.abs(audio_min) > 1.0:
                    print(f"WARNING: Audio values out of range [-1.0, 1.0]! This indicates the audio data is corrupted.")
                    print(f"WARNING: This usually means sounddevice is returning raw buffer data instead of float32.")
                    print(f"WARNING: Attempting to normalize...")

                    # Clip extreme values first
                    audio_np = np.clip(audio_np, -1e6, 1e6)

                    # Normalize to [-1.0, 1.0]
                    max_abs = np.max(np.abs(audio_np))
                    if max_abs > 0:
                        audio_np = audio_np / max_abs
                        print(f"DEBUG: Normalized audio, new range: [{audio_np.min():.6f}, {audio_np.max():.6f}]")
                    else:
                        print("WARNING: Audio is completely silent (all zeros)")
                        return None

                # Check for NaN or inf values BEFORE resampling
                if np.isnan(audio_np).any():
                    print("WARNING: NaN values detected in original audio! Replacing with zeros.")
                    audio_np = np.nan_to_num(audio_np, nan=0.0)
                if np.isinf(audio_np).any():
                    print("WARNING: Inf values detected in original audio! Replacing with zeros.")
                    audio_np = np.nan_to_num(audio_np, posinf=0.0, neginf=0.0)

                # Resample to 16kHz if needed (Whisper requires 16kHz)
                if self.sample_rate != 16000:
                    print(f"DEBUG: Resampling from {self.sample_rate} Hz to 16000 Hz...")
                    num_samples = int(len(audio_np) * 16000 / self.sample_rate)
                    audio_np = signal.resample(audio_np, num_samples)
                    print(f"DEBUG: Resampled to {len(audio_np)} samples")

                    # Check for NaN after resampling
                    if np.isnan(audio_np).any():
                        print("WARNING: NaN values after resampling! Replacing with zeros.")
                        audio_np = np.nan_to_num(audio_np, nan=0.0)
                    if np.isinf(audio_np).any():
                        print("WARNING: Inf values after resampling! Replacing with zeros.")
                        audio_np = np.nan_to_num(audio_np, posinf=0.0, neginf=0.0)

                    audio_min_after = np.min(audio_np)
                    audio_max_after = np.max(audio_np)
                    print(f"DEBUG: Audio range AFTER resampling: min={audio_min_after:.6f}, max={audio_max_after:.6f}")

                # Ensure float32
                audio_np = audio_np.astype(np.float32)

                # Final validation
                if len(audio_np) == 0:
                    print("DEBUG: Audio is empty after processing")
                    return None

                return audio_np

            except Exception as e:
                print(f"ERROR: Failed to process audio chunks: {e}")
                import traceback
                traceback.print_exc()
                return None

        return None

    def stop(self):
        """Stop recording"""
        self.is_recording = False

        # Unhook keyboard listeners
        keyboard.unhook_all()

        print("Recording stopped.")


class TerminalTyper:
    @staticmethod
    def type_text(text):
        """Type text to the currently focused window using clipboard to support Turkish characters"""
        if text:
            # Small delay to ensure window focus
            time.sleep(0.1)

            # Save original clipboard content
            original_clipboard = None
            try:
                original_clipboard = pyperclip.paste()
            except:
                pass

            # Copy text to clipboard
            pyperclip.copy(text)

            # Paste using Ctrl+V
            pyautogui.hotkey('ctrl', 'v')

            # Restore original clipboard content after a short delay
            time.sleep(0.05)
            if original_clipboard is not None:
                try:
                    pyperclip.copy(original_clipboard)
                except:
                    pass

            print(f"Typed: {text}")


def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="Real-time Speech-to-Text with Whisper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python stt_terminal_wasapi.py              # Run with 8-bit quantization (default)
  python stt_terminal_wasapi.py --8bit       # Run with 8-bit quantization (explicit)
  python stt_terminal_wasapi.py --no-8bit    # Run with full precision (no quantization)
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

    args = parser.parse_args()

    print("=" * 60)
    print("Real-time Speech-to-Text Terminal Input (Toggle Mode)")
    print("WASAPI Version with Double-Tap Toggle")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Model: {args.model}")
    print(f"  Language: {args.language}")
    print(f"  8-bit Quantization: {'Enabled' if args.use_8bit else 'Disabled'}")
    print("=" * 60)
    print("\nInstructions:")
    print("1. Double-tap SPACE to START recording")
    print("2. Speak into your microphone")
    print("3. Double-tap SPACE again to STOP recording")
    print("4. Text will be transcribed and typed into the focused terminal")
    print("5. Press Ctrl+C to stop the application")
    print("=" * 60)
    print("\nTip: Double-tap = press Space twice quickly (within 300ms)")
    print("=" * 60)

    # Initialize components
    recorder = None
    try:
        stt = WhisperSTT(
            model_id=args.model,
            use_8bit=args.use_8bit,
            language=args.language
        )
        recorder = AudioRecorder()
        typer = TerminalTyper()

        # Start recording
        recorder.start()

        print("\nReady! Double-tap SPACE to start recording...")

        while True:
            # Check if there are chunks ready for transcription
            if not recorder.chunk_queue.empty():
                try:
                    # Get chunk without blocking
                    audio_chunk = recorder.chunk_queue.get_nowait()

                    # Process the chunk
                    audio_chunk = recorder._process_audio_chunk(audio_chunk)

                    if audio_chunk is not None and len(audio_chunk) > 0:
                        # Check if audio has significant energy (not silence)
                        energy = np.abs(audio_chunk).mean()

                        if energy > 0.001:  # Lower threshold for better detection
                            print(f"[TRANSCRIBING] Chunk duration: {len(audio_chunk)/16000:.2f}s, Energy: {energy:.4f}")

                            # Transcribe
                            text = stt.transcribe(audio_chunk)

                            if text:
                                print(f"[OUTPUT] '{text}'")
                                # Type to focused window immediately
                                typer.type_text(text + " ")
                            else:
                                print("[OUTPUT] (no speech detected)")
                        else:
                            print("[SKIP] Audio chunk too quiet")

                except queue.Empty:
                    pass

            # Check if recording has stopped and all chunks are processed
            if not recorder.recording_active and recorder.chunk_queue.empty():
                if recorder.stop_chunk_processor:
                    print("\n[COMPLETE] All audio processed")
                    print("Ready! Double-tap SPACE to start recording...")
                    # Reset flag
                    recorder.stop_chunk_processor = False

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nStopping...")
        if recorder:
            recorder.stop()
        print("Application closed.")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        if recorder:
            recorder.stop()


if __name__ == "__main__":
    main()
