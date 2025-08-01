# 🚀 Runware AI Integration Guide

## Overview

This guide documents the integration of Runware AI's Bria RMBG 2.0 model for portrait background removal in SmartyCrop. The integration provides superior portrait processing quality with sub-second inference times and cost-effective pricing.

## 🎯 Key Features

- **Model**: Bria RMBG 2.0 (`runware:110@1`) - Latest AI model optimized for portraits
- **Output**: RGBA PNG with transparent background for seamless compositing
- **Fallback**: Automatic fallback to existing u2netp model if Runware fails
- **Cost Tracking**: Built-in cost monitoring with configurable daily limits
- **Metrics**: Prometheus metrics for API calls, costs, and processing times

## 🔧 Configuration

### Environment Variables

Add these to your `.env` file:

```bash
# Runware AI Configuration
RUNWARE_API_KEY=your_api_key_here
ENABLE_RUNWARE_PORTRAIT=true
RUNWARE_MODEL=runware:110@1
RUNWARE_COST_LIMIT_PER_DAY=10.0
```

### Getting Started

1. **Sign up for Runware**:
   - Visit https://my.runware.ai/signup
   - Create an account
   - Get your API key from the dashboard

2. **Install dependencies**:
   ```bash
   pip install runware
   ```

3. **Enable in configuration**:
   - Set `ENABLE_RUNWARE_PORTRAIT=true`
   - Add your API key

## 📊 Usage

### Portrait Mode Processing

When a portrait image is detected (based on aspect ratio and size), the system will:

1. Use Runware Bria RMBG 2.0 for background removal
2. Return RGBA PNG with transparent background
3. Support all existing background replacement options:
   - Solid colors
   - Custom images
   - Gradients
   - Blur effects
   - Transparent (no background)

### API Endpoints

The integration works transparently with existing endpoints:

```bash
# Portrait background removal
POST /api/v1/process
{
  "mode": "portrait",
  "background": {
    "type": "color",
    "value": "#FF0000"
  }
}
```

## 📈 Monitoring

### Prometheus Metrics

- `runware_api_calls_total{status, model}` - Total API calls
- `runware_api_cost_total{model}` - Total cost in cents
- `runware_processing_time_seconds{model}` - Processing time histogram

### Health Check

```bash
GET /api/v1/health

{
  "services": {
    "runware": {
      "status": "enabled",
      "model": "runware:110@1",
      "api_key_configured": true
    }
  }
}
```

## 💰 Cost Management

### Pricing
- Runware charges per API call
- Typical cost: $0.0025 per image
- Daily limit configurable via `RUNWARE_COST_LIMIT_PER_DAY`

### Cost Tracking
- Automatic daily cost reset
- Blocks requests when daily limit exceeded
- Metrics exported for monitoring

## 🧪 Testing

### Test Script

Run the included test script:

```bash
export RUNWARE_API_KEY=your_api_key_here
python test_runware_portrait.py
```

This will:
1. Create a test portrait image
2. Remove background using Runware
3. Apply different background colors
4. Show cost and performance metrics

### Manual Testing

1. Upload a portrait image via the web UI
2. Select portrait mode
3. Choose background options
4. Verify results

## 🔄 Migration Path

### Phase 1: Testing (Current)
- Feature flag controlled via `ENABLE_RUNWARE_PORTRAIT`
- Manual testing with sample images
- Monitor costs and performance

### Phase 2: A/B Testing
- Enable for 10% of portrait requests
- Compare quality metrics with u2netp
- Track user satisfaction

### Phase 3: Full Rollout
- Enable for all portrait processing
- Keep u2netp as fallback
- Monitor long-term costs

## 🐛 Troubleshooting

### Common Issues

1. **API Key Not Working**
   - Verify key is correct
   - Check Runware dashboard for credits
   - Ensure key has correct permissions

2. **High Costs**
   - Adjust `RUNWARE_COST_LIMIT_PER_DAY`
   - Monitor metrics for usage patterns
   - Consider caching frequently processed images

3. **Slow Processing**
   - Check network latency to Runware API
   - Verify image sizes aren't too large
   - Consider using WebSocket API for lower latency

### Debug Logging

Enable debug logs:
```python
import structlog
logger = structlog.get_logger()
logger.setLevel("DEBUG")
```

## 🚨 Fallback Behavior

If Runware fails, the system automatically falls back to:
1. Existing u2netp model for portraits
2. u2net model for general images
3. Simulation mode if all AI models fail

## 📝 Removed Features

As part of this integration, we removed unused ModNet references:
- Removed `enable_modnet` configuration
- Cleaned up ModNet loading code
- Removed ModNet metrics

## 🔗 Resources

- [Runware Documentation](https://runware.ai/docs/)
- [API Reference](https://runware.ai/docs/en/image-editing/background-removal)
- [Python SDK](https://pypi.org/project/runware/)

---

**Version**: 1.0.0  
**Last Updated**: 2025-01-31  
**Status**: Ready for Testing