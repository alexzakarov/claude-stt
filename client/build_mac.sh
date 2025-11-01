#!/bin/bash
# Build script for macOS STT Client

echo "======================================"
echo "STT Client - macOS Build Script"
echo "======================================"
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "WARNING: This script is designed for macOS"
    echo "Current OS: $OSTYPE"
    echo ""
fi

# Check Python version
echo "Checking Python version..."
python3 --version

# Check if PyInstaller is installed
echo ""
echo "Checking PyInstaller..."
if ! python3 -m pip show pyinstaller > /dev/null 2>&1; then
    echo "PyInstaller not found. Installing..."
    python3 -m pip install pyinstaller
else
    echo "PyInstaller is already installed"
fi

# Install required dependencies
echo ""
echo "Installing/Checking dependencies..."
python3 -m pip install -r requirements.txt

# Clean previous builds
echo ""
echo "Cleaning previous builds..."
rm -rf build dist __pycache__ *.spec

# Build the application
echo ""
echo "Building STT-Client for macOS..."
pyinstaller --noconfirm \
    --onefile \
    --console \
    --name "STT-Client" \
    --hidden-import "numpy.core._methods" \
    --hidden-import "numpy.lib.format" \
    --hidden-import "scipy.signal" \
    --hidden-import "scipy.special._ufuncs_cxx" \
    --hidden-import "sounddevice" \
    --hidden-import "websockets" \
    --hidden-import "keyboard" \
    --hidden-import "pyautogui" \
    --hidden-import "pyperclip" \
    --exclude-module "tensorflow" \
    --exclude-module "torch" \
    --exclude-module "torchvision" \
    --exclude-module "torchaudio" \
    --exclude-module "transformers" \
    --exclude-module "pandas" \
    --exclude-module "matplotlib" \
    --exclude-module "IPython" \
    --exclude-module "jupyter" \
    --exclude-module "pytest" \
    --exclude-module "sklearn" \
    --exclude-module "cv2" \
    --exclude-module "PIL" \
    --exclude-module "tkinter" \
    client.py

# Check if build was successful
if [ -f "dist/STT-Client" ]; then
    echo ""
    echo "======================================"
    echo "Build successful!"
    echo "======================================"
    echo ""
    echo "Executable location: dist/STT-Client"
    echo ""

    # Make executable
    chmod +x dist/STT-Client

    # Show file size
    echo "File size:"
    du -h dist/STT-Client

    echo ""
    echo "To run the application:"
    echo "  ./dist/STT-Client"
    echo ""
    echo "Or with custom server:"
    echo "  ./dist/STT-Client --server ws://10.10.5.82:8765"
    echo ""
else
    echo ""
    echo "======================================"
    echo "Build failed!"
    echo "======================================"
    echo "Please check the error messages above."
    exit 1
fi
