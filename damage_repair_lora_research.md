# Damage Repair LoRA Models Research
*Research Date: August 7, 2025*

## Overview
Comprehensive research on the best damage repair LoRA models for photo restoration, compatible with RunWare API and other AI platforms.

## Top Damage Repair LoRA Models

### 1. Better Picture, More Details LoRA ⭐⭐⭐⭐⭐
- **CivitAI ID:** `126343`
- **Version:** v6.4
- **Compatibility:** SDXL 1.0, RunWare ready
- **User Rating:** 5 stars from 1,193 users
- **Downloads:** 1,855+
- **Recommended Weight:** 0.6-0.8 (start with 0.7)
- **Trigger Words:** None required
- **Features:** 
  - Enhances eyes, skin, hair details
  - Adds sharpening and crispness
  - General photo enhancement
- **CFG Scale:** 7-10
- **Sampling Steps:** 20-30

### 2. FLUX Image Upgrader/Detail Maximizer
- **CivitAI ID:** `562866`
- **Version:** v0.3
- **Compatibility:** FLUX, ILLUSTRIOUS, SDXL, SD 1.5
- **Recommended Weight:** 0.25-1.0 (optimal: 0.5)
- **Features:**
  - Image upgrading and detail maximization
  - Contrast fix for low CFG
  - General enhancement without triggers
- **Last Updated:** April 2025

### 3. Realistic Facial Skin Details
- **CivitAI ID:** `98986`
- **Version:** v1.0
- **Recommended Weight:** 0.4-0.6 (start with 0.5)
- **Specialization:** Face restoration, skin texture
- **Warning:** Face restore mode NOT recommended
- **Best for:** Facial damage repair and skin enhancement

### 4. Old Photo Restoration Workflow
- **CivitAI ID:** `656739`
- **Type:** ComfyUI Workflow
- **Version:** v1.0
- **File Size:** 2.46 MB
- **User Rating:** 5 stars from 24 users
- **Downloads:** 897+
- **Special Requirements:** Requires "Bringing Old Photos Back to Life" GitHub repository components

### 5. FLUX Image Enhancer by Dever
- **CivitAI ID:** `658922`
- **Version:** v1.0
- **Compatibility:** FLUX
- **Recommended Weight:** 0.25-1.0 (optimal: 0.5)
- **Trigger Words:** None required
- **Features:** General image enhancement

### 6. Face Restoration XL
- **CivitAI ID:** `365915`
- **Type:** SDXL Checkpoint
- **Version:** v1.0
- **Specialization:** Face quality restoration for img2img workflows
- **Use Case:** Specifically designed for facial damage repair

## RunWare API Implementation

### General Photo Damage Repair
```json
{
  "taskType": "imageInference",
  "model": "runware:101@1",
  "seedImage": "base64_encoded_damaged_photo",
  "loras": [
    {
      "model": "civitai:126343",
      "weight": 0.7
    }
  ],
  "positivePrompt": "restore damaged photo, enhance details, remove scratches, professional photo restoration",
  "negativePrompt": "blurry, low quality, artifacts, over-processed, plastic skin",
  "CFGScale": 8,
  "steps": 25,
  "height": 1024,
  "width": 1024
}
```

### Severe Damage (Scratches, Tears)
```json
{
  "loras": [
    {
      "model": "civitai:126343",
      "weight": 0.8
    },
    {
      "model": "civitai:562866",
      "weight": 0.4
    }
  ],
  "positivePrompt": "restore old damaged photograph, remove deep scratches and tears, repair torn edges, enhance faded colors"
}
```

### Face-Specific Restoration
```json
{
  "loras": [
    {
      "model": "civitai:98986",
      "weight": 0.5
    },
    {
      "model": "civitai:126343",
      "weight": 0.6
    }
  ],
  "positivePrompt": "restore facial features, enhance skin texture, repair face damage, natural skin tones"
}
```

## Weight Parameter Guidelines

| Damage Level | Weight Range | Recommended | Use Case |
|--------------|-------------|-------------|----------|
| Light scratches | 0.3-0.5 | 0.4 | Minor surface damage |
| Medium damage | 0.5-0.7 | 0.6 | Visible scratches, some fading |
| Heavy damage | 0.7-0.9 | 0.8 | Deep scratches, tears, significant damage |
| Face restoration | 0.4-0.6 | 0.5 | Facial damage, skin issues |
| Color restoration | 0.3-0.6 | 0.5 | Faded colors, color balance |

## Optimal Prompts

### Positive Prompts
**General Restoration:**
```
"restore old damaged photograph, remove scratches and tears, enhance faded colors, professional photo restoration, high quality, detailed"
```

**Face Restoration:**
```
"restore facial features, enhance skin texture, natural skin tones, repair face damage, professional portrait restoration"
```

**Vintage Photos:**
```
"restore vintage photograph, remove age spots and scratches, enhance contrast, bring back original colors"
```

### Negative Prompts
```
"blurry, low quality, artifacts, over-processed, plastic skin, unnatural colors, distorted features"
```

## Model-Specific Settings

### Better Picture LoRA (126343)
- **Best CFG:** 8-10
- **Best Steps:** 20-30
- **Weight Range:** 0.6-0.8
- **Works well with:** Any base model
- **Specialty:** General enhancement

### FLUX Image Upgrader (562866)
- **Best CFG:** 1-2 (FLUX models)
- **Best Steps:** 15-25
- **Weight Range:** 0.3-0.6
- **Works well with:** FLUX architecture
- **Specialty:** Detail enhancement, contrast

### Realistic Facial Skin (98986)
- **Best CFG:** 7-9
- **Best Steps:** 20-25
- **Weight Range:** 0.4-0.6
- **Works well with:** SDXL models
- **Specialty:** Face and skin restoration

## Best Practices

### 1. Layered Approach
- Use multiple LoRAs with different weights
- Start with lower weights and increase gradually
- Test combinations on small sections first

### 2. Preprocessing Tips
- Clean obvious dust/noise before AI processing
- Scan at high resolution when possible
- Save original before any AI processing

### 3. Processing Order
1. Apply general enhancement LoRA first
2. Use specialized face LoRA for portraits
3. Apply upscaling as final step
4. Fine-tune with multiple passes if needed

### 4. Quality Control
- Compare results at 100% zoom
- Check for artifacts or over-processing
- Maintain natural appearance
- Preserve original character of the photo

## Cost Considerations

### RunWare Pricing
- **Starting cost:** $0.0006 per image
- **Batch processing:** Available for multiple photos
- **Automatic optimization:** Faster inference included

### Processing Time
- **Single image:** 3-5 minutes average
- **High resolution:** Requires more processing time
- **Multiple LoRAs:** Slightly longer processing

## Limitations and Considerations

### Technical Limitations
- VRAM requirements: 8GB+ recommended for high-res
- Processing time increases with image size
- Some models work better with specific architectures

### Quality Limitations
- Cannot restore completely missing information
- Heavy processing may introduce artifacts
- Results depend on original photo quality
- Face restoration may alter appearance slightly

## Future Updates
This document will be updated as new LoRA models become available and as RunWare API evolves. Check CivitAI regularly for new photo restoration models.

---
*Generated by Claude Code for iconExtractor project*
*Last updated: August 7, 2025*