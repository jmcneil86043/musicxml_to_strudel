#!/bin/bash
# Setup script for MusicXML to Strudel Converter development environment

echo "Setting up MusicXML to Strudl Converter development environment..."

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install development requirements if requested
if [ "$1" = "dev" ]; then
    echo "Installing development dependencies..."
    pip install -r requirements-dev.txt
else
    echo "Installing production dependencies..."
    # Currently no production dependencies needed
    echo "No external dependencies required for basic functionality."
fi

echo ""
echo "Setup complete!"
echo ""
echo "To activate the virtual environment manually, run:"
echo "  source venv/bin/activate"
echo ""
echo "To test the converter, run:"
echo "  python src/converter.py \"sample_input/Collab with Skitter V2.musicxml\""
echo ""
echo "To deactivate the virtual environment, run:"
echo "  deactivate"
