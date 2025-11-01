# -*- coding: utf-8 -*-
"""
List available audio input devices
"""
import pyaudio

print("=" * 60)
print("Available Audio Devices")
print("=" * 60)

p = pyaudio.PyAudio()

print(f"\nTotal devices: {p.get_device_count()}")
print("\n" + "-" * 60)

# List all devices
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    print(f"\nDevice {i}: {info['name']}")
    print(f"  Max Input Channels: {info['maxInputChannels']}")
    print(f"  Max Output Channels: {info['maxOutputChannels']}")
    print(f"  Default Sample Rate: {info['defaultSampleRate']}")

    if info['maxInputChannels'] > 0:
        print("  -> CAN BE USED AS INPUT (Microphone)")

print("\n" + "-" * 60)

# Get default devices
try:
    default_input = p.get_default_input_device_info()
    print(f"\nDefault Input Device: {default_input['name']}")
    print(f"  Index: {default_input['index']}")
except Exception as e:
    print(f"\nNo default input device found: {e}")

try:
    default_output = p.get_default_output_device_info()
    print(f"\nDefault Output Device: {default_output['name']}")
    print(f"  Index: {default_output['index']}")
except Exception as e:
    print(f"\nNo default output device found: {e}")

p.terminate()
print("\n" + "=" * 60)
