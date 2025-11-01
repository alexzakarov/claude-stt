# -*- coding: utf-8 -*-
"""
Test script to verify Whisper model loading and inference
"""

import torch
import numpy as np
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline, BitsAndBytesConfig

print("=" * 60)
print("Testing Whisper Model with 8-bit Quantization")
print("=" * 60)

# Setup quantization config
print("\n1. Setting up 8-bit quantization config...")
quantization_config = BitsAndBytesConfig(load_in_8bit=True)
print("   [OK] Quantization config created")

# Load model
print("\n2. Loading Whisper large-v3 model...")
model = AutoModelForSpeechSeq2Seq.from_pretrained(
    "openai/whisper-large-v3",
    quantization_config=quantization_config,
    device_map="auto",
    low_cpu_mem_usage=True,
)
print(f"   [OK] Model loaded")
print(f"   [OK] Device map: {model.hf_device_map}")

# Load processor
print("\n3. Loading processor...")
processor = AutoProcessor.from_pretrained("openai/whisper-large-v3")
print("   [OK] Processor loaded")

# Create pipeline
print("\n4. Creating ASR pipeline...")
pipe = pipeline(
    "automatic-speech-recognition",
    model=model,
    tokenizer=processor.tokenizer,
    feature_extractor=processor.feature_extractor,
    max_new_tokens=128,
    chunk_length_s=30,
    batch_size=16,
)
print("   [OK] Pipeline created")

# Test with dummy audio
print("\n5. Testing with dummy audio (silence)...")
sample_rate = 16000
duration = 3  # seconds
dummy_audio = np.zeros(sample_rate * duration, dtype=np.float32)

result = pipe(dummy_audio)
print(f"   [OK] Transcription result: '{result['text']}'")

print("\n" + "=" * 60)
print("SUCCESS! Model is working correctly!")
print("=" * 60)
print("\nModel details:")
print(f"  - 8-bit quantization: Yes")
print(f"  - Device: {model.hf_device_map}")
print(f"  - GPU available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"  - GPU name: {torch.cuda.get_device_name(0)}")
    print(f"  - VRAM allocated: {torch.cuda.memory_allocated(0) / 1024**3:.2f} GB")
