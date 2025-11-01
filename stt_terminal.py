"""
Real-time Speech-to-Text Terminal Input
Uses Whisper large-v3 with 8-bit quantization for efficient inference
"""

import torch
import pyaudio
import numpy as np
import threading
import queue
import time
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline, BitsAndBytesConfig
import pyautogui
import keyboard
import sys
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


class AudioRecorder:
    def __init__(self, sample_rate=16000, device_index=None):
        """Initialize audio recorder with push-to-talk"""
        self.sample_rate = sample_rate
        self.format = pyaudio.paInt16
        self.channels = 1
        self.device_index = device_index

        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_recording = False
        self.is_space_pressed = False
        self.audio_queue = queue.Queue()

        # Auto-detect input device if not specified
        if self.device_index is None:
            self.device_index = self._find_input_device()

        # Setup keyboard listener
        keyboard.on_press_key("space", self._on_space_press)
        keyboard.on_release_key("space", self._on_space_release)

    def _find_input_device(self):
        """Find a working input device"""
        print("\nSearching for audio input devices...")

        # Try default input first
        try:
            default_input = self.audio.get_default_input_device_info()
            print(f"Found default input: {default_input['name']}")
            return default_input['index']
        except:
            pass

        # Priority list - prefer "Mikrofon" over "Stereo Karışımı"
        preferred_keywords = ["mikrofon", "microphone", "mic"]

        input_devices = []
        for i in range(self.audio.get_device_count()):
            try:
                info = self.audio.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    input_devices.append((i, info))
            except:
                continue

        if not input_devices:
            raise RuntimeError("No audio input device found! Please connect a microphone.")

        # Try to find preferred device
        for keyword in preferred_keywords:
            for idx, info in input_devices:
                if keyword in info['name'].lower():
                    print(f"Found preferred input device {idx}: {info['name']}")
                    return idx

        # Use first available
        idx, info = input_devices[0]
        print(f"Using first available input device {idx}: {info['name']}")
        return idx

    def _on_space_press(self, event):
        """Called when space key is pressed"""
        if not self.is_space_pressed:
            self.is_space_pressed = True
            # Clear queue for fresh recording
            while not self.audio_queue.empty():
                try:
                    self.audio_queue.get_nowait()
                except queue.Empty:
                    break
            print("\n[RECORDING] Space pressed - recording started...")

    def _on_space_release(self, event):
        """Called when space key is released"""
        if self.is_space_pressed:
            self.is_space_pressed = False
            print("[STOPPED] Space released - processing audio...")

    def start(self):
        """Start audio stream in blocking mode (callback mode doesn't work on this device)"""
        device_info = self.audio.get_device_info_by_index(self.device_index)
        print(f"\nUsing audio device: {device_info['name']}")
        print(f"Device default sample rate: {device_info['defaultSampleRate']}")

        # Try to open with device's native sample rate first if 16kHz doesn't work
        sample_rates_to_try = [self.sample_rate, int(device_info['defaultSampleRate'])]

        # Try all available input devices with different configurations
        all_devices = []
        for i in range(self.audio.get_device_count()):
            try:
                info = self.audio.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    all_devices.append((i, info))
            except:
                continue

        for dev_idx, dev_info in all_devices:
            print(f"\nTrying device {dev_idx}: {dev_info['name']}")
            device_rates = [16000, int(dev_info['defaultSampleRate']), 44100, 48000]

            for rate in device_rates:
                for channels in [1, 2]:  # Try both mono and stereo
                    try:
                        print(f"  Trying {rate} Hz, {channels} channel(s)...")
                        # Use blocking mode instead of callback
                        self.stream = self.audio.open(
                            format=self.format,
                            channels=channels,
                            rate=rate,
                            input=True,
                            input_device_index=dev_idx,
                            frames_per_buffer=1024
                        )
                        self.sample_rate = rate
                        self.channels = channels
                        self.device_index = dev_idx
                        self.is_recording = True
                        print(f"\n✓ SUCCESS! Using device {dev_idx}: {dev_info['name']}")
                        print(f"  Sample rate: {rate} Hz, Channels: {channels}")

                        # Start background thread to read audio
                        self._recording_thread = threading.Thread(target=self._record_loop, daemon=True)
                        self._recording_thread.start()
                        return
                    except Exception as e:
                        continue

        raise RuntimeError("Could not open any audio input device! Check if other apps are using the microphone.")

    def _record_loop(self):
        """Background thread to continuously read audio from stream"""
        print("[THREAD] Audio recording thread started")
        while self.is_recording:
            try:
                # Read audio data from stream (blocking)
                data = self.stream.read(1024, exception_on_overflow=False)

                # Only save if space is pressed
                if self.is_space_pressed:
                    self.audio_queue.put(data)
            except Exception as e:
                if self.is_recording:  # Only print if we're still supposed to be recording
                    print(f"[THREAD] Error reading audio: {e}")
                break
        print("[THREAD] Audio recording thread stopped")

    def get_audio_chunk(self, timeout=0.5):
        """Get accumulated audio chunk when space is released"""
        audio_data = []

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

        if audio_data:
            # Convert to numpy array
            audio_bytes = b''.join(audio_data)
            audio_np = np.frombuffer(audio_bytes, dtype=np.int16)

            # If stereo, convert to mono by averaging channels
            if self.channels == 2:
                audio_np = audio_np.reshape(-1, 2)
                audio_np = audio_np.mean(axis=1).astype(np.int16)
                print(f"DEBUG: Converted stereo to mono")

            # Normalize to float32
            audio_float = audio_np.astype(np.float32) / 32768.0
            print(f"DEBUG: Converted to {len(audio_float)} samples at {self.sample_rate} Hz")

            # Resample to 16kHz if needed (Whisper requires 16kHz)
            if self.sample_rate != 16000:
                print(f"DEBUG: Resampling from {self.sample_rate} Hz to 16000 Hz...")
                num_samples = int(len(audio_float) * 16000 / self.sample_rate)
                audio_float = signal.resample(audio_float, num_samples)
                print(f"DEBUG: Resampled to {len(audio_float)} samples")

            return audio_float
        return None

    def stop(self):
        """Stop recording"""
        self.is_recording = False

        # Unhook keyboard listeners
        keyboard.unhook_all()

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.audio.terminate()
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
    print("=" * 60)
    print("\nInstructions:")
    print("1. Press and HOLD SPACE key to start recording")
    print("2. Speak into your microphone while holding SPACE")
    print("3. Release SPACE key when done speaking")
    print("4. Text will be automatically typed into the focused terminal")
    print("5. Press Ctrl+C to stop the application")
    print("=" * 60)
    print("\nNOTE: Application must run with administrator privileges on Windows")
    print("      to capture keyboard events globally.")
    print("=" * 60)

    # Initialize components
    recorder = None
    try:
        stt = WhisperSTT()
        recorder = AudioRecorder(sample_rate=16000)
        typer = TerminalTyper()

        # Start recording
        recorder.start()

        print("\nReady! Press and hold SPACE to record...")

        while True:
            # Wait for space press
            while not recorder.is_space_pressed:
                time.sleep(0.1)

            # Get audio chunk (waits until space is released)
            audio_chunk = recorder.get_audio_chunk()

            print(f"DEBUG: audio_chunk type={type(audio_chunk)}, is None={audio_chunk is None}")
            if audio_chunk is not None:
                print(f"DEBUG: audio_chunk length={len(audio_chunk)}")

            if audio_chunk is not None and len(audio_chunk) > 0:
                # Check if audio has significant energy (not silence)
                energy = np.abs(audio_chunk).mean()
                print(f"Audio captured - Duration: {len(audio_chunk)/recorder.sample_rate:.2f}s, Energy: {energy:.4f}")

                if energy > 0.01:  # Threshold for silence detection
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
                print("WARNING: No audio data captured! Queue might be empty.")
                print("Try holding SPACE longer while speaking.")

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
