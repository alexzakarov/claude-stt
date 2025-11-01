# STT Server

WebSocket server that receives audio from clients, performs Whisper model inference, and sends back transcribed text.

## Features

- **WebSocket Server**: Handles multiple concurrent clients
- **Whisper Model**: Uses OpenAI's Whisper for accurate speech recognition
- **8-bit Quantization**: Optional 8-bit quantization to reduce VRAM usage (default: enabled)
- **GPU Acceleration**: Automatically uses CUDA if available
- **Multi-language Support**: Supports multiple languages (default: Turkish)
- **Streaming**: Processes audio chunks as they arrive

## Requirements

- Python 3.8+
- NVIDIA GPU with CUDA support (recommended, CPU also supported)
- 8GB+ VRAM for large-v3 model (4GB with 8-bit quantization)

## Installation

1. Install PyTorch with CUDA support (if you have an NVIDIA GPU):
```bash
# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CPU only
pip install torch torchvision torchaudio
```

2. Install other dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage (Default Settings)

```bash
python server.py
```

This will:
- Load `openai/whisper-large-v3` model with 8-bit quantization
- Use Turkish language (`tr`)
- Listen on `localhost:8765`

### Custom Model

```bash
# Use medium model (faster, less accurate)
python server.py --model openai/whisper-medium

# Use large-v2 model
python server.py --model openai/whisper-large-v2
```

### Different Language

```bash
# English
python server.py --language en

# German
python server.py --language de

# French
python server.py --language fr
```

### Disable 8-bit Quantization (Full Precision)

```bash
python server.py --no-8bit
```

### Listen on All Interfaces (Remote Access)

```bash
python server.py --host 0.0.0.0 --port 8765
```

## Command-Line Arguments

- `--model`: Model ID from HuggingFace (default: `openai/whisper-large-v3`)
  - Options: `openai/whisper-tiny`, `openai/whisper-base`, `openai/whisper-small`, `openai/whisper-medium`, `openai/whisper-large-v2`, `openai/whisper-large-v3`
- `--language`: Language code (default: `tr`)
  - Examples: `en`, `de`, `fr`, `es`, `it`, `pt`, `nl`, `ru`, `zh`, `ja`, `ko`
- `--8bit`: Enable 8-bit quantization (default: enabled)
- `--no-8bit`: Disable 8-bit quantization (use full precision)
- `--host`: Server host (default: `localhost`, use `0.0.0.0` for all interfaces)
- `--port`: Server port (default: `8765`)

## Model Sizes and VRAM Requirements

| Model | Parameters | VRAM (FP16) | VRAM (8-bit) | Speed | Accuracy |
|-------|-----------|-------------|--------------|-------|----------|
| tiny | 39M | ~1 GB | ~0.5 GB | Fastest | Lowest |
| base | 74M | ~1 GB | ~0.5 GB | Very Fast | Low |
| small | 244M | ~2 GB | ~1 GB | Fast | Medium |
| medium | 769M | ~5 GB | ~2.5 GB | Medium | Good |
| large-v2 | 1.5B | ~10 GB | ~5 GB | Slow | Very Good |
| large-v3 | 1.5B | ~10 GB | ~5 GB | Slow | Best |

## How It Works

1. **Model Loading**: Loads Whisper model on startup (can take 1-2 minutes)
2. **WebSocket Server**: Starts listening for client connections
3. **Receive Audio**: Receives audio chunks from clients via WebSocket
4. **Transcription**: Processes audio through Whisper model
5. **Send Text**: Sends transcribed text back to client

## WebSocket Protocol

### Client → Server (Audio)

```json
{
  "type": "audio",
  "data": [0.1, 0.2, ...],  // Float32 array
  "sample_rate": 16000
}
```

### Server → Client (Transcription)

```json
{
  "type": "transcription",
  "text": "transcribed text"
}
```

### Server → Client (Error)

```json
{
  "type": "error",
  "message": "error description"
}
```

## Performance Tips

1. **Use 8-bit quantization**: Reduces VRAM usage by ~50% with minimal accuracy loss
2. **Use smaller models**: For real-time applications, consider `medium` or `small`
3. **GPU acceleration**: CUDA significantly faster than CPU (10-20x speedup)
4. **Batch size**: Server processes one chunk at a time (no batching yet)

## Troubleshooting

### CUDA out of memory
- Use 8-bit quantization: `python server.py --8bit`
- Use a smaller model: `python server.py --model openai/whisper-medium`
- Close other GPU-intensive applications

### Slow transcription on CPU
- This is expected - CPU inference is 10-20x slower than GPU
- Consider using a smaller model: `python server.py --model openai/whisper-small`

### Model download fails
- Check your internet connection
- HuggingFace models are downloaded on first run (~3GB for large-v3)
- Models are cached in `~/.cache/huggingface/`

### Connection issues
- Check firewall settings
- Verify the port is not in use: `netstat -an | findstr 8765`
- For remote access, use `--host 0.0.0.0`

## Notes

- First run will download the model from HuggingFace (~3GB for large-v3)
- Model is cached and subsequent runs are faster
- Server can handle multiple clients concurrently
- Audio chunks with low energy (< 0.001) are skipped to save computation
