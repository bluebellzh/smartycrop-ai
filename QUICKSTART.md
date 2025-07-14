# 🚀 Icon Extractor - Quick Start Guide

Get up and running with Icon Extractor in just 2 minutes!

## 🌟 Option 1: Lite Version (Recommended for Getting Started)

The lite version runs completely locally with no external dependencies.

### One-Command Start
```bash
make lite
```

That's it! The application will:
- ✅ Create a Python virtual environment
- ✅ Install all dependencies
- ✅ Set up local storage
- ✅ Initialize SQLite database
- ✅ Start the API server
- ✅ Start the frontend (if Node.js is installed)

### Access the Application
- 🌐 **API**: http://localhost:8000
- 📚 **API Docs**: http://localhost:8000/docs
- ⚛️ **Frontend**: http://localhost:3000 (if available)

### Test Icon Extraction
```bash
# Using the API directly
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@icons.jpeg" \
  -F "grid_rows=3" \
  -F "grid_cols=4"

# Or run the test script
make test-lite
```

### Stop the Lite Version
```bash
make lite-stop
```

## 🐍 Option 2: Python Script Only

If you just want to test the core extraction algorithm:

```bash
# Extract with auto-detection
python perfect-icon-extractor.py icons.jpeg

# Extract with manual grid
python perfect-icon-extractor.py animal_moods.jpeg -g 4 4
```

## 🐳 Option 3: Docker (Lite Version)

```bash
# Start with Docker
make lite-docker

# Stop Docker
docker-compose -f docker-compose.lite.yml down
```

## 📊 Check Status

```bash
# See what's running
make status
```

## 🧹 Cleanup

```bash
# Clean temporary files
make clean

# Remove all data
make clean-all
```

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Check what's using port 8000
lsof -i :8000

# Use a different port
API_PORT=8001 make lite
```

### Dependencies Failed to Install
```bash
# Install manually
pip install -r requirements-lite.txt
```

### Frontend Not Starting
```bash
# Install Node.js first
# Then install frontend dependencies
cd frontend && npm install
```

## 📈 Next Steps

1. **Upload an Image**: Use the web interface or API to upload an icon grid
2. **Configure Grid**: Specify rows and columns (e.g., 3×4)
3. **Download Results**: Get individual PNG files for each icon

Ready for production? Check out the [full deployment guide](docs/DEPLOYMENT.md)!

---

Need help? 
- 📚 Read the [full documentation](docs/)
- 🐛 Report [issues on GitHub](https://github.com/yourusername/iconextractor/issues)
- 💬 Join our [Discord community](https://discord.gg/yourinvite)