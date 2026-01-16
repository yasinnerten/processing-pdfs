#!/bin/bash

# Setup script for PDF processing with LlamaParse
# This script ensures Python 3.12 is used for compatibility

set -e  # Exit on any error

echo "🚀 Setting up PDF processing environment..."

# Check for Python 3.12
if command -v python3.12 &> /dev/null; then
    echo "✅ Found Python 3.12"
    PYTHON_CMD="python3.12"
elif python3 --version 2>&1 | grep -q "3.12"; then
    echo "✅ Found Python 3.12 (as python3)"
    PYTHON_CMD="python3"
else
    echo "❌ Python 3.12 is required but not found."
    echo "Please install Python 3.12 or ensure it's available as 'python3.12' or 'python3'"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment with Python 3.12..."
$PYTHON_CMD -m venv venv

# Activate and install dependencies
echo "📥 Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Verify installation
echo "🔍 Verifying installation..."
python --version
python -c "import llama_cloud_services; print('✅ llama_cloud_services installed')"
python -c "import dotenv; print('✅ python-dotenv installed')"
python -c "import pandas; print('✅ pandas installed')"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Add your LlamaParse API key to .env file"
echo "2. Run: python test_pdfs.py"
echo ""
echo "To activate the environment manually:"
echo "  source venv/bin/activate"