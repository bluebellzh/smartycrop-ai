#!/bin/bash
# Fix LZMA module error for Python

echo "🔧 Fixing LZMA module error..."
echo "================================"

# Check current Python version
echo "Current Python: $(which python)"
echo "Python version: $(python --version)"

# Option 1: Try to install lzma development files (macOS)
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo ""
    echo "📦 Installing xz (contains lzma) via Homebrew..."
    if command -v brew >/dev/null 2>&1; then
        brew install xz
        echo "✅ xz installed"
    else
        echo "⚠️  Homebrew not found. Please install Homebrew first."
    fi
fi

# Option 2: Use system Python temporarily
echo ""
echo "🐍 Alternative Solution: Use system Python"
echo "=========================================="

# Check if system Python has lzma
echo "Checking system Python for lzma support..."
/usr/bin/python3 -c "import lzma; print('✅ System Python has LZMA support')" 2>/dev/null || echo "❌ System Python also lacks LZMA"

# Option 3: Reinstall Python with pyenv including lzma
echo ""
echo "🔨 To fix with pyenv (recommended):"
echo "===================================="
echo "1. First install xz:"
echo "   brew install xz"
echo ""
echo "2. Then reinstall Python with pyenv:"
echo "   pyenv install 3.10.9 --force"
echo ""
echo "3. Recreate your virtual environment:"
echo "   rm -rf venv"
echo "   python -m venv venv"
echo "   source venv/bin/activate"
echo "   pip install -r requirements-enhanced.txt"

# Option 4: Work around the issue
echo ""
echo "🚀 Quick Workaround (use this for now):"
echo "========================================"
echo "We'll modify the install script to skip model pre-downloading"

# Create a modified install script without pre-download
cat > install_ai_no_predownload.sh << 'EOF'
#!/bin/bash
# Install AI dependencies without pre-downloading models

echo "🤖 Installing AI Processing Dependencies (No Pre-download)"
echo "========================================================="

# Check if we're in a virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  No virtual environment detected"
    echo "Creating and activating virtual environment..."
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi
    
    source venv/bin/activate || { echo "❌ Failed to activate virtual environment"; exit 1; }
fi

echo "📦 Installing AI libraries..."
echo "This may take a few minutes..."

# Upgrade pip first
pip install --upgrade pip

# Install rembg and dependencies
echo ""
echo "1️⃣ Installing rembg for background removal..."
pip install rembg || echo "⚠️  rembg installation had warnings"

# Install ONNX runtime (CPU version for compatibility)
echo ""
echo "2️⃣ Installing ONNX runtime..."
pip install onnxruntime

# Install pillow-heif for HEIC support
echo ""
echo "3️⃣ Installing HEIC support..."
pip install pillow-heif

# Skip model pre-downloading due to LZMA issue
echo ""
echo "⚠️  Skipping model pre-download due to LZMA module issue"
echo "Models will be downloaded on first use"

# Test installation (basic import only)
echo ""
echo "5️⃣ Testing AI installation..."
python -c "
try:
    import rembg
    print('✅ rembg is installed')
except ImportError:
    print('❌ rembg installation failed')

try:
    import onnxruntime
    print('✅ ONNX runtime is installed')
except ImportError:
    print('❌ ONNX runtime installation failed')

try:
    import pillow_heif
    print('✅ HEIC support is installed')
except ImportError:
    print('⚠️  HEIC support not available')
"

echo ""
echo "✨ AI dependencies installed!"
echo "⚠️  Note: Models will download on first use"
echo ""
echo "🚀 Start the application with: ./start-lite.sh"
EOF

chmod +x install_ai_no_predownload.sh

echo ""
echo "✅ Created install_ai_no_predownload.sh"
echo ""
echo "To install AI dependencies without the LZMA error:"
echo "./install_ai_no_predownload.sh"
echo ""
echo "The AI models will download automatically when you first use each mode."