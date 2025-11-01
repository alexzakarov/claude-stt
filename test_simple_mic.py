# Simple mic test without exclusive access
import pyaudio
import numpy as np

p = pyaudio.PyAudio()

print("Testing Stereo Mix device (usually always works)...")

# Try Stereo Mix first (Device 5)
try:
    stream = p.open(
        format=pyaudio.paInt16,
        channels=2,
        rate=44100,
        input=True,
        input_device_index=5,
        frames_per_buffer=1024
    )
    print("SUCCESS! Stereo Mix works!")
    print("Recording 2 seconds...")

    data = []
    for i in range(int(44100 / 1024 * 2)):
        chunk = stream.read(1024, exception_on_overflow=False)
        data.append(chunk)

    stream.stop_stream()
    stream.close()

    # Check if we got audio
    audio_bytes = b''.join(data)
    audio_np = np.frombuffer(audio_bytes, dtype=np.int16)
    energy = np.abs(audio_np).mean()
    print(f"Audio energy: {energy}")

    if energy > 10:
        print("✓ Audio detected! Stereo Mix is working.")
    else:
        print("⚠ No audio detected. Play some sound and try again.")

except Exception as e:
    print(f"Failed: {e}")

p.terminate()
