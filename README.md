# Speech-to-Text (STT) Client-Server System

Real-time speech-to-text system with client-server architecture. Client captures audio and sends it to the server via WebSocket. Server performs Whisper model inference and sends back transcribed text, which is automatically typed to the terminal.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                           CLIENT                                │
│  ┌──────────────┐    ┌─────────────┐    ┌──────────────────┐   │
│  │   Microphone │ -> │   Audio     │ -> │   WebSocket      │   │
│  │   Capture    │    │  Processing │    │   Client         │   │
│  └──────────────┘    └─────────────┘    └──────────────────┘   │
│                                                   │              │
│                                                   v              │
│                                          ┌──────────────────┐   │
│                                          │   Terminal       │   │
│                                          │   Typer          │   │
│                                          └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ^                    |
                              |                    v
                         (WebSocket)          (Audio Chunks)
                              |                    |
                              v                    v
┌─────────────────────────────────────────────────────────────────┐
│                           SERVER                                │
│  ┌──────────────┐    ┌─────────────┐    ┌──────────────────┐   │
│  │  WebSocket   │ -> │   Whisper   │ -> │   WebSocket      │   │
│  │  Server      │    │   Model     │    │   Response       │   │
│  └──────────────┘    └─────────────┘    └──────────────────┘   │
│                                                                 │
│                      (Transcribed Text)                         │
└─────────────────────────────────────────────────────────────────┘
```

## Features

### Client
- ✅ Audio capture from microphone (WASAPI)
- ✅ Double-tap SPACE toggle for recording
- ✅ Real-time audio streaming to server
- ✅ Automatic text typing to terminal
- ✅ Full Turkish character support (ş, ğ, ü, ö, ç, ı)
- ✅ Configurable chunk duration
- ✅ Automatic audio device selection

### Server
- ✅ WebSocket server for multiple clients
- ✅ Whisper model inference (GPU/CPU)
- ✅ 8-bit quantization for VRAM efficiency
- ✅ Multi-language support
- ✅ Real-time transcription
- ✅ Concurrent client handling

## Quick Start

### 1. Install Dependencies

#### Server (GPU Machine)
```bash
cd server

# Install PyTorch with CUDA (for GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install other dependencies
pip install -r requirements.txt
```

#### Client (Local Machine)
```bash
cd client
pip install -r requirements.txt
```

### 2. Start Server

```bash
cd server
python server.py
```

**Note**: First run will download the Whisper model (~3GB for large-v3). This may take a few minutes.

### 3. Start Client

```bash
cd client
python client.py
```

### 4. Use the System

1. Double-tap SPACE to start recording
2. Speak into your microphone
3. Double-tap SPACE to stop recording
4. Transcribed text will be automatically typed to your terminal

## Configuration

### Client Options

```bash
# Connect to remote server
python client.py --server ws://192.168.1.100:8765

# Change chunk duration (default: 10 seconds)
python client.py --chunk-duration 5
```

### Server Options

```bash
# Use different model (faster, less accurate)
python server.py --model openai/whisper-medium

# Different language
python server.py --language en

# Full precision (no 8-bit quantization)
python server.py --no-8bit

# Listen on all interfaces (for remote access)
python server.py --host 0.0.0.0 --port 8765
```

## Deployment Scenarios

### Scenario 1: Local Development (Same Machine)

```bash
# Terminal 1: Start server
cd server
python server.py

# Terminal 2: Start client
cd client
python client.py
```

### Scenario 2: Remote Server (Different Machines)

```bash
# On GPU Server (e.g., 192.168.1.100):
cd server
python server.py --host 0.0.0.0 --port 8765

# On Local Client:
cd client
python client.py --server ws://192.168.1.100:8765
```

### Scenario 3: Cloud Server

```bash
# On Cloud Server (e.g., AWS/GCP with GPU):
cd server
python server.py --host 0.0.0.0 --port 8765

# On Local Client:
cd client
python client.py --server ws://YOUR_SERVER_IP:8765
```

**Security Note**: For production, use `wss://` (WebSocket Secure) instead of `ws://`.

## System Requirements

### Client
- Python 3.8+
- Windows (WASAPI support)
- Microphone/audio input device
- Minimal CPU/RAM requirements

### Server
- Python 3.8+
- For GPU: NVIDIA GPU with 4GB+ VRAM (8GB+ recommended)
- For CPU: Modern multi-core CPU (slower than GPU)
- 8GB+ RAM
- 10GB+ disk space (for model cache)

## Model Comparison

| Model | VRAM (8-bit) | Speed | Accuracy | Best For |
|-------|--------------|-------|----------|----------|
| tiny | 0.5 GB | Fastest | Lowest | Testing, demos |
| small | 1 GB | Fast | Medium | Real-time, embedded |
| medium | 2.5 GB | Medium | Good | Balanced performance |
| large-v3 | 5 GB | Slow | Best | High accuracy needed |

## Troubleshooting

### Client Issues

**No audio device found**
- Check microphone connection
- Verify Windows audio settings
- Run with administrator privileges

**Connection refused**
- Ensure server is running
- Check firewall settings
- Verify server IP and port

**Turkish characters not working**
- Ensure `pyperclip` is installed
- Terminal must support Ctrl+V paste
- Check terminal UTF-8 encoding

### Server Issues

**CUDA out of memory**
- Use 8-bit quantization (default)
- Try smaller model: `--model openai/whisper-medium`
- Close other GPU applications

**Slow transcription**
- Use GPU instead of CPU
- Use smaller model
- Reduce chunk duration on client

**Model download fails**
- Check internet connection
- Models cached in `~/.cache/huggingface/`
- Manually download and place in cache

## Advanced Usage

### Custom Model Path

```bash
# Server
python server.py --model /path/to/custom/whisper/model

# Use Hugging Face model variants
python server.py --model openai/whisper-large-v3-turbo
```

### Multiple Clients

The server supports multiple concurrent clients. Each client can connect independently:

```bash
# Client 1
python client.py --server ws://server:8765

# Client 2
python client.py --server ws://server:8765
```

### Production Deployment

For production use, consider:
- Use HTTPS/WSS for secure communication
- Add authentication
- Implement rate limiting
- Use process manager (PM2, systemd, etc.)
- Monitor GPU/CPU usage
- Add logging and error handling

## Project Structure

```
claude-stt/
├── client/
│   ├── client.py           # Client application
│   ├── requirements.txt    # Client dependencies
│   └── README.md          # Client documentation
├── server/
│   ├── server.py          # Server application
│   ├── requirements.txt   # Server dependencies
│   └── README.md          # Server documentation
├── README.md              # This file
└── stt_terminal_wasapi.py # Original standalone version (legacy)
```

## License

This project is provided as-is for educational and research purposes.

## Acknowledgments

- OpenAI Whisper for the speech recognition model
- HuggingFace Transformers for model hosting and utilities
- WebSockets library for real-time communication
