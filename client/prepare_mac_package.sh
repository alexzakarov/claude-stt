#!/bin/bash
# Script to prepare macOS deployment package
# Run this script AFTER building on Mac

echo "=========================================="
echo "STT Client - macOS Package Preparation"
echo "=========================================="
echo ""

# Check if dist/STT-Client exists
if [ ! -f "dist/STT-Client" ]; then
    echo "ERROR: dist/STT-Client not found!"
    echo "Please run ./build_mac.sh first"
    exit 1
fi

# Create package directory
PACKAGE_DIR="STT-Client-macOS"
echo "Creating package directory: $PACKAGE_DIR"
rm -rf "$PACKAGE_DIR"
mkdir -p "$PACKAGE_DIR"

# Copy executable
echo "Copying executable..."
cp dist/STT-Client "$PACKAGE_DIR/"
chmod +x "$PACKAGE_DIR/STT-Client"

# Copy documentation
echo "Copying documentation..."
cp QUICKSTART_MAC.md "$PACKAGE_DIR/README.md"
cp MAC_DEPLOYMENT_STEPS.md "$PACKAGE_DIR/DEPLOYMENT.md"

# Create simple run script
echo "Creating run script..."
cat > "$PACKAGE_DIR/run.sh" << 'RUNSCRIPT'
#!/bin/bash
# Simple launcher for STT-Client

# Get script directory
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the client
"$DIR/STT-Client" "$@"
RUNSCRIPT

chmod +x "$PACKAGE_DIR/run.sh"

# Create README
cat > "$PACKAGE_DIR/README.txt" << 'README'
STT Client for macOS
====================

Quick Start:
1. Open Terminal
2. Navigate to this folder: cd path/to/STT-Client-macOS
3. Run: chmod +x STT-Client
4. Run: xattr -d com.apple.quarantine STT-Client
5. Run: ./STT-Client

Or use the run script:
  chmod +x run.sh
  ./run.sh

For detailed instructions, see README.md

Default Server: ws://10.10.5.82:8765
README

# Create version info
cat > "$PACKAGE_DIR/VERSION.txt" << VERSIONINFO
STT Client - macOS Build
Version: 1.0.0
Build Date: $(date)
Platform: $(uname -m) ($(uname -s))
Python: $(python3 --version 2>&1)
VERSIONINFO

# Show package contents
echo ""
echo "Package contents:"
ls -lh "$PACKAGE_DIR"

# Create zip file
ZIP_NAME="${PACKAGE_DIR}.zip"
echo ""
echo "Creating zip file: $ZIP_NAME"
rm -f "$ZIP_NAME"
zip -r "$ZIP_NAME" "$PACKAGE_DIR"

# Calculate size
PACKAGE_SIZE=$(du -sh "$PACKAGE_DIR" | cut -f1)
ZIP_SIZE=$(du -sh "$ZIP_NAME" | cut -f1)

echo ""
echo "=========================================="
echo "Package created successfully!"
echo "=========================================="
echo ""
echo "Package directory: $PACKAGE_DIR ($PACKAGE_SIZE)"
echo "Zip file: $ZIP_NAME ($ZIP_SIZE)"
echo ""
echo "To test:"
echo "  cd $PACKAGE_DIR"
echo "  ./run.sh"
echo ""
echo "To distribute:"
echo "  Send $ZIP_NAME to users"
echo ""
