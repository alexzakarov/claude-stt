#!/bin/bash
# Master deployment script for macOS
# This script handles everything: build, package, and prepare for distribution

set -e  # Exit on error

echo "=========================================="
echo "STT Client - Complete macOS Deployment"
echo "=========================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    print_error "This script must be run on macOS"
    print_warning "Current OS: $OSTYPE"
    echo ""
    echo "Please transfer this directory to a Mac and run there."
    exit 1
fi

print_status "Running on macOS"

# Check Python version
echo ""
echo "Checking Python..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 not found"
    echo "Please install Python 3: brew install python3"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
print_status "Python found: $PYTHON_VERSION"

# Check/Install PyInstaller
echo ""
echo "Checking PyInstaller..."
if ! python3 -m pip show pyinstaller &> /dev/null; then
    print_warning "PyInstaller not found. Installing..."
    python3 -m pip install pyinstaller
fi
print_status "PyInstaller ready"

# Install dependencies
echo ""
echo "Installing dependencies..."
python3 -m pip install -q -r requirements.txt
print_status "Dependencies installed"

# Clean previous builds
echo ""
echo "Cleaning previous builds..."
rm -rf build dist __pycache__ *.pyc
rm -rf STT-Client-macOS STT-Client-macOS.zip
print_status "Cleaned"

# Build the executable
echo ""
echo "=========================================="
echo "Building executable..."
echo "=========================================="
echo ""

chmod +x build_mac.sh
./build_mac.sh

if [ ! -f "dist/STT-Client" ]; then
    print_error "Build failed! dist/STT-Client not found"
    exit 1
fi

print_status "Build successful"

# Prepare package
echo ""
echo "=========================================="
echo "Preparing distribution package..."
echo "=========================================="
echo ""

chmod +x prepare_mac_package.sh
./prepare_mac_package.sh

if [ ! -f "STT-Client-macOS.zip" ]; then
    print_error "Package creation failed!"
    exit 1
fi

print_status "Package created"

# Final summary
echo ""
echo "=========================================="
echo "Deployment Complete! ✅"
echo "=========================================="
echo ""
echo "📦 Files created:"
echo "  1. dist/STT-Client (executable)"
echo "  2. STT-Client-macOS/ (package directory)"
echo "  3. STT-Client-macOS.zip (distribution file)"
echo ""
echo "📊 Sizes:"
du -sh dist/STT-Client
du -sh STT-Client-macOS
du -sh STT-Client-macOS.zip
echo ""
echo "🧪 Test the executable:"
echo "  ./dist/STT-Client"
echo ""
echo "📤 Distribute to users:"
echo "  Send STT-Client-macOS.zip"
echo ""
echo "📝 User instructions:"
echo "  1. Unzip the file"
echo "  2. cd STT-Client-macOS"
echo "  3. chmod +x STT-Client"
echo "  4. xattr -d com.apple.quarantine STT-Client"
echo "  5. ./STT-Client"
echo ""
echo "🎉 Deployment ready!"
echo ""
