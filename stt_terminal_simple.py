# -*- coding: utf-8 -*-
"""
Real-time Speech-to-Text Terminal Input (Push-to-Talk) - Simple Version
Uses microphone with simple blocking mode - no complex threading
"""

import torch
import sounddevice as sd
import numpy as np
import time
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline, BitsAndBytesConfig
import pyautogui
import keyboard
from scipy import signal


class WhisperSTT:
    def __init__(self, model_id="openai/whisper-large-v3"):
        """Initialize Whisper model with 8-bit quantization"""
        print("Loading Whisper model with 8-bit quantization...")

        # Setup quantization config
        quantization_config = BitsAndBytesConfig(load_in_8bit=True)

        self.torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

        # Load model with 8-bit quantization
        self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
            model_id,
            quantization_config=quantization_config,
            device_map="auto",
            low_cpu_mem_usage=True,
        )

        self.processor = AutoProcessor.from_pretrained(model_id)

        # Create pipeline - no device argument when using accelerate
        self.pipe = pipeline(
            "automatic-speech-recognition",
            model=self.model,
            tokenizer=self.processor.tokenizer,
            feature_extractor=self.processor.feature_extractor,
            max_new_tokens=128,
            chunk_length_s=30,
            batch_size=16,
        )

        print(f"Model loaded successfully")
        print(f"Using 8-bit quantization: Yes")
        print(f"Device map: {self.model.hf_device_map}")

    def transcribe(self, audio_data):
        """Transcribe audio data to text"""
        try:
            result = self.pipe(audio_data)
            return result["text"].strip()
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""


class SimpleAudioRecorder:
    def __init__(self):
        """Initialize simple audio recorder"""
        self.is_space_pressed = False
        self.recording = False

        # Find input device
        print("\nSearching for audio input devices...")
        devices = sd.query_devices()
        input_devices = [(i, d) for i, d in enumerate(devices) if d['max_input_channels'] > 0]

        if not input_devices:
            raise RuntimeError("No audio input devices found!")

        # Use first input device
        self.device_idx, device_info = input_devices[0]
        self.sample_rate = int(device_info['default_samplerate'])

        print(f"Using device [{self.device_idx}]: {device_info['name']}")
        print(f"Sample rate: {self.sample_rate} Hz")

        # Setup keyboard listener
        keyboard.on_press_key("space", self._on_space_press)
        keyboard.on_release_key("space", self._on_space_release)

        self.recording = True

    def _on_space_press(self, event):
        """Called when space key is pressed"""
        if not self.is_space_pressed:
            self.is_space_pressed = True
            print("\n[RECORDING] Space pressed - recording started...")

    def _on_space_release(self, event):
        """Called when space key is released"""
        if self.is_space_pressed:
            self.is_space_pressed = False
            print("[STOPPED] Space released - processing audio...")

    def record_audio(self, max_duration=10):
        """Record audio while space is pressed - BLOCKING MODE"""

        # Wait for space press
        while not self.is_space_pressed and self.recording:
            time.sleep(0.1)

        if not self.recording:
            return None

        # Start recording
        audio_chunks = []
        start_time = time.time()

        try:
            # Record in small chunks while space is pressed
            while self.is_space_pressed and self.recording:
                # Check max duration
                if time.time() - start_time > max_duration:
                    print(f"[WARNING] Max duration {max_duration}s reached")
                    break

                # Record 0.1 second chunk
                chunk_samples = int(0.1 * self.sample_rate)
                audio_chunk = sd.rec(
                    chunk_samples,
                    samplerate=self.sample_rate,
                    channels=1,
                    device=self.device_idx,
                    dtype='float32'
                )
                sd.wait()  # Wait for recording to complete

                audio_chunks.append(audio_chunk)

        except Exception as e:
            print(f"[ERROR] Recording failed: {e}")
            return None

        # Combine chunks
        if not audio_chunks:
            print("[WARNING] No audio chunks recorded")
            return None

        audio_np = np.concatenate(audio_chunks, axis=0).flatten()
        duration = len(audio_np) / self.sample_rate

        print(f"DEBUG: Recorded {len(audio_chunks)} chunks")
        print(f"DEBUG: Total samples: {len(audio_np)} at {self.sample_rate} Hz")
        print(f"DEBUG: Duration: {duration:.2f}s")
        print(f"DEBUG: Audio range: min={audio_np.min():.4f}, max={audio_np.max():.4f}")

        # Resample to 16kHz if needed (Whisper requires 16kHz)
        if self.sample_rate != 16000:
            print(f"DEBUG: Resampling from {self.sample_rate} Hz to 16000 Hz...")
            num_samples = int(len(audio_np) * 16000 / self.sample_rate)
            audio_np = signal.resample(audio_np, num_samples)
            print(f"DEBUG: Resampled to {len(audio_np)} samples")

        return audio_np.astype(np.float32)

    def stop(self):
        """Stop recording"""
        self.recording = False
        keyboard.unhook_all()
        print("Recording stopped.")


class TerminalTyper:
    @staticmethod
    def type_text(text):
        """Type text to the currently focused window"""
        if text:
            # Small delay to ensure window focus
            time.sleep(0.1)
            pyautogui.write(text, interval=0.01)
            print(f"Typed: {text}")


def main():
    print("=" * 60)
    print("Real-time Speech-to-Text Terminal Input (Push-to-Talk)")
    print("Simple Blocking Mode Version")
    print("=" * 60)
    print("\nInstructions:")
    print("1. Press and HOLD SPACE key to start recording")
    print("2. Speak into your microphone while holding SPACE")
    print("3. Release SPACE key when done speaking")
    print("4. Text will be automatically typed into the focused terminal")
    print("5. Press Ctrl+C to stop the application")
    print("=" * 60)

    # Initialize components
    recorder = None
    try:
        stt = WhisperSTT()
        recorder = SimpleAudioRecorder()
        typer = TerminalTyper()

        print("\nReady! Press and hold SPACE to record...")

        while True:
            # Record audio (blocks until space is pressed and released)
            audio_chunk = recorder.record_audio(max_duration=10)

            if audio_chunk is not None and len(audio_chunk) > 0:
                # Check if audio has significant energy (not silence)
                energy = np.abs(audio_chunk).mean()
                print(f"Audio energy: {energy:.4f}")

                if energy > 0.001:  # Lower threshold
                    print("Transcribing...")

                    # Transcribe
                    text = stt.transcribe(audio_chunk)

                    if text:
                        print(f"Transcribed: '{text}'")
                        # Type to focused window
                        typer.type_text(text + " ")
                    else:
                        print("No speech detected or transcription failed")
                else:
                    print("Audio too quiet - no speech detected")

                print("\nReady! Press and hold SPACE to record...")
            else:
                print("WARNING: No audio data captured!")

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
