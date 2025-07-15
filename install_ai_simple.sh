#!/bin/bash
# Simple AI installation without model pre-download

echo "🤖 Installing AI Dependencies (Simple Version)"
echo "============================================="

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ No virtual environment found. Please create one first:"
    echo "   python -m venv venv"
    exit 1
fi

echo "📦 Installing core AI libraries..."

# Install dependencies one by one to isolate any issues
echo "1️⃣ Installing pillow-heif for HEIC support..."
pip install pillow-heif || echo "⚠️ HEIC support installation had issues"

echo ""
echo "2️⃣ Installing ONNX runtime..."
pip install onnxruntime || echo "⚠️ ONNX runtime installation had issues"

echo ""
echo "3️⃣ Installing rembg (this may take a moment)..."
pip install rembg || echo "⚠️ rembg installation had issues"

echo ""
echo "✅ Installation complete!"
echo ""
echo "⚠️ Note: Due to the LZMA issue, AI models will download on first use."
echo "   The first time you use each mode, it may take 1-2 minutes to download the model."
echo ""
echo "🚀 You can now start the application with: ./start-lite.sh"
echo ""
echo "💡 To fix the LZMA issue permanently:"
echo "   1. brew install xz"
echo "   2. pyenv install 3.10.9 --force"
echo "   3. Recreate your virtual environment"