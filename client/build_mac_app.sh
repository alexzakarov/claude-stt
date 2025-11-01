#!/bin/bash
# Build script for macOS STT Client (.app bundle)

echo "======================================"
echo "STT Client - macOS App Bundle Build"
echo "======================================"
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "WARNING: This script is designed for macOS"
    echo "Current OS: $OSTYPE"
    echo ""
fi

# Create spec file for .app bundle
cat > STT-Client-app.spec << 'EOF'
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

excludes = [
    'tensorflow', 'torch', 'torchvision', 'torchaudio',
    'transformers', 'pandas', 'matplotlib', 'IPython',
    'jupyter', 'notebook', 'pytest', 'sklearn', 'cv2',
    'PIL', 'tkinter', 'wx', 'PyQt5', 'PyQt6',
]

a = Analysis(
    ['client.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'numpy.core._methods',
        'numpy.lib.format',
        'scipy.signal',
        'scipy.special._ufuncs_cxx',
        'sounddevice',
        'websockets',
        'keyboard',
        'pyautogui',
        'pyperclip',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='STT-Client',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

app = BUNDLE(
    exe,
    name='STT-Client.app',
    icon=None,
    bundle_identifier='com.stt.client',
    info_plist={
        'CFBundleName': 'STT Client',
        'CFBundleDisplayName': 'STT Client',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSMicrophoneUsageDescription': 'This app needs access to your microphone to record audio for transcription.',
        'NSAppleEventsUsageDescription': 'This app needs to control keyboard events for automation.',
        'LSMinimumSystemVersion': '10.13.0',
    },
)
EOF

echo "Created spec file for .app bundle"
echo ""

# Install dependencies
echo "Checking dependencies..."
python3 -m pip install -q -r requirements.txt
python3 -m pip install -q pyinstaller

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist __pycache__

# Build the .app bundle
echo ""
echo "Building STT-Client.app..."
pyinstaller --noconfirm STT-Client-app.spec

# Check if build was successful
if [ -d "dist/STT-Client.app" ]; then
    echo ""
    echo "======================================"
    echo "Build successful!"
    echo "======================================"
    echo ""
    echo "Application bundle: dist/STT-Client.app"
    echo ""

    # Show bundle size
    echo "Bundle size:"
    du -sh dist/STT-Client.app

    echo ""
    echo "To run the application:"
    echo "  open dist/STT-Client.app"
    echo ""
    echo "Or from command line:"
    echo "  ./dist/STT-Client.app/Contents/MacOS/STT-Client"
    echo ""

    # Create a simple launcher script
    cat > dist/run-stt-client.sh << 'LAUNCHER'
#!/bin/bash
# Simple launcher for STT-Client.app

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the app with parameters
"$DIR/STT-Client.app/Contents/MacOS/STT-Client" "$@"
LAUNCHER

    chmod +x dist/run-stt-client.sh
    echo "Created launcher script: dist/run-stt-client.sh"
    echo ""
    echo "Usage:"
    echo "  ./dist/run-stt-client.sh"
    echo "  ./dist/run-stt-client.sh --server ws://10.10.5.82:8765"
    echo ""
else
    echo ""
    echo "======================================"
    echo "Build failed!"
    echo "======================================"
    echo "Please check the error messages above."
    exit 1
fi
