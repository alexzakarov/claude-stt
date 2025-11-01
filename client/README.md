# STT Client

Audio capture client that sends audio to the STT server via WebSocket and types the transcribed text to the terminal.

## Features

- **Audio Capture**: Captures audio from your microphone using WASAPI
- **Double-tap Toggle**: Press SPACE twice quickly to start/stop recording
- **Streaming**: Sends audio chunks to server in real-time (configurable chunk duration)
- **WebSocket Communication**: Sends audio to server and receives transcribed text
- **Terminal Typing**: Automatically types transcribed text to the focused terminal
- **Turkish Character Support**: Full support for Turkish characters (ş, ğ, ü, ö, ç, ı) via clipboard

## Requirements

- Python 3.8+
- Windows (WASAPI support)
- Microphone/audio input device

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage (Connect to localhost)

```bash
python client.py
```

### Connect to Remote Server

```bash
python client.py --server ws://192.168.1.100:8765
```

### Custom Chunk Duration

```bash
python client.py --chunk-duration 5
```

## Command-Line Arguments

- `--server`: WebSocket server URL (default: `ws://localhost:8765`)
- `--chunk-duration`: Audio chunk duration in seconds (default: `10`)

## How It Works

1. **Start the client**: Run `python client.py`
2. **Double-tap SPACE**: Press SPACE twice quickly (within 300ms) to start recording
3. **Speak**: The audio is captured and sent to the server in chunks
4. **Receive text**: Server transcribes and sends back text
5. **Auto-type**: Text is automatically typed to the focused terminal
6. **Stop**: Double-tap SPACE again to stop recording

## Audio Device Selection

The client automatically selects the best available audio input device with the following priority:

1. RDP Remote Audio (highest priority when using Remote Desktop)
2. Physical microphones
3. Bluetooth/Remote audio devices
4. Loopback/Stereo Mix (system audio)
5. Line-in

Within each category: WASAPI > MME > DirectSound > WDM-KS

## Troubleshooting

### No audio device found
- Make sure you have a microphone connected
- Check Windows audio settings
- Try running with administrator privileges

### Connection refused
- Make sure the server is running
- Check the server IP and port
- Verify firewall settings

### Turkish characters not working
- Make sure `pyperclip` is installed
- The terminal must support Ctrl+V paste operation
- Some terminals may require special configuration for UTF-8 support

## Notes

- The client preserves your original clipboard content
- Audio is resampled to 16kHz before sending (required by Whisper)
- Quiet audio chunks (energy < 0.001) are automatically skipped
