# LZMA Module Error Fix Guide

## The Problem

You're seeing this error:
```
ModuleNotFoundError: No module named '_lzma'
```

This happens because Python was compiled without LZMA support, which is required by the `pooch` library used by `rembg`.

## Quick Solution (Use This Now)

1. **Install AI dependencies without pre-downloading models:**
   ```bash
   ./install_ai_simple.sh
   ```

2. **Start the application:**
   ```bash
   ./start-lite.sh
   ```

3. **The app will work!** Models will download automatically on first use.

## What This Means

- ✅ All features work normally
- ⚠️ First time using each mode will take 1-2 minutes to download the model
- ✅ After first use, models are cached and load instantly

## Permanent Fix (Do Later)

### Option 1: Reinstall Python with LZMA support

1. **Install xz (provides LZMA):**
   ```bash
   brew install xz
   ```

2. **Reinstall Python with pyenv:**
   ```bash
   pyenv install 3.10.9 --force
   ```

3. **Recreate virtual environment:**
   ```bash
   rm -rf venv
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements-enhanced.txt
   ```

### Option 2: Use Homebrew Python

1. **Install Python via Homebrew:**
   ```bash
   brew install python@3.10
   ```

2. **Create venv with Homebrew Python:**
   ```bash
   rm -rf venv
   /usr/local/bin/python3.10 -m venv venv
   source venv/bin/activate
   pip install -r requirements-enhanced.txt
   ```

### Option 3: Use Conda/Miniconda

Conda Python distributions include LZMA by default:
```bash
conda create -n iconextractor python=3.10
conda activate iconextractor
pip install -r requirements-enhanced.txt
```

## Testing If Fixed

```bash
python -c "import lzma; print('✅ LZMA is working!')"
```

## Model Download Locations

When models download on first use, they're saved to:
- `~/.u2net/` - Model cache directory
- Models are about 170MB each
- Once downloaded, they're reused automatically

## Current Status

The application works perfectly with the fallback approach:
- Icon extraction: Uses OpenCV (no models needed)
- Portrait/Object/Background: Downloads models on first use
- All features functional
- Just a one-time delay for model downloads

Don't let this error block you - the app works great!