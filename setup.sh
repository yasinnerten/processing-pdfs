#!/bin/bash

# Setup script for PDF processing with LlamaParse
# This script ensures Python 3.12 is used for compatibility

set -e  # Exit on any error

echo "🚀 Setting up PDF processing environment..."

# Check for Python 3.12 with multiple strategies
PYTHON_CMD=""
PYTHON_PATH=""

# Strategy 1: Check for python3.12 command
if command -v python3.12 &> /dev/null; then
    PYTHON_CMD="python3.12"
    PYTHON_PATH=$(which python3.12)
    echo "✅ Found Python 3.12 at: $PYTHON_PATH"

# Strategy 2: Check if python3 is 3.12
elif python3 --version 2>&1 | grep -q "3.12"; then
    PYTHON_CMD="python3"
    PYTHON_PATH=$(which python3)
    echo "✅ Found Python 3.12 (as python3) at: $PYTHON_PATH"

# Strategy 3: Check common installation paths on macOS
elif [ -f "/opt/homebrew/bin/python3.12" ]; then
    PYTHON_CMD="/opt/homebrew/bin/python3.12"
    PYTHON_PATH="/opt/homebrew/bin/python3.12"
    echo "✅ Found Python 3.12 at: $PYTHON_PATH"

elif [ -f "/usr/local/bin/python3.12" ]; then
    PYTHON_CMD="/usr/local/bin/python3.12"
    PYTHON_PATH="/usr/local/bin/python3.12"
    echo "✅ Found Python 3.12 at: $PYTHON_PATH"

elif [ -f "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12" ]; then
    PYTHON_CMD="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12"
    PYTHON_PATH="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12"
    echo "✅ Found Python 3.12 at: $PYTHON_PATH"

else
    echo "❌ Python 3.12 is required but not found."
    echo "Please install Python 3.12. Common installation methods:"
    echo "1. brew install python@3.12"
    echo "2. Download from python.org"
    echo "3. Use pyenv: pyenv install 3.12.0"
    exit 1
fi

# Verify Python version
echo "🔍 Verifying Python version..."
if ! $PYTHON_CMD --version | grep -q "Python 3.12"; then
    echo "❌ Found Python but not 3.12: $($PYTHON_CMD --version)"
    exit 1
fi

# Clean up any existing venv
if [ -d "venv" ]; then
    echo "🧹 Removing existing virtual environment..."
    rm -rf venv
fi

# Create virtual environment with explicit Python path
echo "📦 Creating virtual environment with Python 3.12..."
$PYTHON_CMD -m venv venv

# Activate and install dependencies in correct order
echo "📥 Installing dependencies..."
source venv/bin/activate

# Upgrade pip first
pip install --upgrade pip

# Install Pydantic v1 first (critical for compatibility)
echo "📥 Installing Pydantic v1 for compatibility..."
pip install "pydantic[v1]<2.0"

# Install other dependencies
echo "📥 Installing remaining dependencies..."
pip install -r requirements.txt

# Verify installation
echo "🔍 Verifying installation..."
python --version

# Test imports
echo "🔍 Testing imports..."
python -c "import pydantic; print(f'✅ Pydantic {pydantic.VERSION} installed')"
python -c "import llama_cloud_services; print('✅ llama_cloud_services installed')"
python -c "import dotenv; print('✅ python-dotenv installed')"
python -c "import pandas; print('✅ pandas installed')"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Run: python test_api.py (to test API connectivity)"
echo "2. Run: python test_pdfs.py (to process PDFs)"
echo ""
echo "To activate the environment manually:"
echo "  source venv/bin/activate"