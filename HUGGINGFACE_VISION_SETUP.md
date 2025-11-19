# 🤖 Hugging Face Vision Model Setup

## Overview
We've switched from Gemini to **Hugging Face BLIP-2** for medical image analysis:
- ✅ **Images**: BLIP-2 (Hugging Face) - Local, free, no API costs
- ✅ **Text/PDFs**: Gemini API - Keeps existing functionality

---

## Installation Steps

### 1. Install Required Packages

```bash
pip install transformers torch torchvision pillow accelerate
```

**For GPU support (recommended):**
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

**For CPU only:**
```bash
pip install torch torchvision
```

### 2. Model Download

The model will download automatically on first use (~5GB):
- **Model**: `Salesforce/blip2-opt-2.7b`
- **Processor**: `Salesforce/blip-image-captioning-large`
- **Size**: ~5GB total
- **Location**: `~/.cache/huggingface/`

---

## How It Works

### Image Processing Flow:

```
1. User uploads medical image (X-ray, CT, MRI, etc.)
   ↓
2. BLIP-2 model analyzes image with multiple prompts:
   - "What type of medical scan is this?"
   - "What body part is shown?"
   - "Describe any abnormalities"
   - "What is the overall impression?"
   ↓
3. Structured JSON output created:
   {
     "image_type": "Chest X-ray",
     "body_part": "Thorax",
     "findings": {...},
     "impression": "...",
     "confidence": 0.75
   }
   ↓
4. Stored in database linked to patient
```

### Text/PDF Processing (Unchanged):

```
PDFs/Documents → Gemini API → Extract patient data
```

---

## Model Comparison

| Feature | BLIP-2 (Current) | Gemini | LLaVA-Med |
|---------|------------------|--------|-----------|
| **Cost** | Free | Pay per API call | Free |
| **Privacy** | Local (private) | Cloud (API) | Local (private) |
| **Speed** | Fast (GPU) | Fast | Medium |
| **Accuracy** | Good | Excellent | Very Good |
| **Medical Training** | General | General | Medical-specific |
| **Size** | 5GB | N/A | 7-13GB |

---

## Alternative Models

### Option 1: LLaVA-Med (Better for Medical)
```python
# In study_api_routes.py, replace model loading with:
from transformers import LlavaNextProcessor, LlavaNextForConditionalGeneration

processor = LlavaNextProcessor.from_pretrained("llava-hf/llava-v1.6-mistral-7b-hf")
model = LlavaNextForConditionalGeneration.from_pretrained(
    "llava-hf/llava-v1.6-mistral-7b-hf",
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True
).to(device)
```

### Option 2: BiomedCLIP (Specialized Medical)
```python
from transformers import AutoModel, AutoTokenizer

model = AutoModel.from_pretrained("microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224")
# Note: Requires different processing pipeline
```

### Option 3: Keep Gemini for Images Too
```python
# Revert to Gemini by using the old code
# Just need to set GEMINI_API_KEY environment variable
```

---

## Performance Tips

### 1. GPU Acceleration
```python
# Check if GPU is available
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
```

### 2. Model Caching
Models are cached after first download. To change cache location:
```bash
export HF_HOME=/path/to/cache
```

### 3. Batch Processing
For multiple images, process in batches for better performance.

---

## Testing

### 1. Test Image Upload

```bash
# Start backend
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

### 2. Upload Test Image

1. Open browser: `http://localhost:3000`
2. Go to a study
3. Click "Process Images (AI)" (purple button)
4. Select a patient
5. Upload a medical image
6. Check backend logs for processing details

### 3. Expected Output

```
============================================================
[IMAGE PROCESSING] Processing 1 images for patient 12
============================================================
[IMAGE PROCESSING] Patient: Sravan Kumar (ID: 12)
[IMAGE PROCESSING] Loading vision model...
[IMAGE PROCESSING] Model loaded on cuda

[IMAGE 1/1] Processing: ct_scan.jpg
[IMAGE 1] Analyzing with vision model...
[IMAGE 1] Analysis complete: CT Scan
[IMAGE 1] ✅ Stored in database (file_id: 45)

============================================================
[IMAGE PROCESSING] Complete: 1/1 successful
============================================================
```

---

## Troubleshooting

### Issue: Model download fails
```bash
# Set proxy if needed
export HF_ENDPOINT=https://hf-mirror.com

# Or download manually
huggingface-cli download Salesforce/blip2-opt-2.7b
```

### Issue: Out of memory (GPU)
```python
# Use smaller model or CPU
model = Blip2ForConditionalGeneration.from_pretrained(
    "Salesforce/blip2-opt-2.7b",
    torch_dtype=torch.float32,  # Use float32 instead of float16
    device_map="cpu"  # Force CPU
)
```

### Issue: Slow processing
- Use GPU if available
- Reduce `max_new_tokens` in generation
- Process images in smaller batches

---

## Next Steps

1. ✅ Install dependencies: `pip install transformers torch pillow`
2. ✅ Restart backend server
3. ✅ Test with sample medical image
4. 📊 Optional: Switch to LLaVA-Med for better medical accuracy
5. 🎨 Optional: Add findings display in Patient Dashboard

---

## Summary

**Current Setup:**
- 🖼️ **Images**: BLIP-2 (Hugging Face) - Free, local, private
- 📄 **PDFs/Text**: Gemini API - Existing functionality
- 💾 **Storage**: SQLite database
- 🔗 **Linking**: Automatic patient association

**Benefits:**
- ✅ No API costs for image processing
- ✅ Medical data stays local (privacy)
- ✅ Works offline
- ✅ Customizable prompts
- ✅ Can switch models easily

**Trade-offs:**
- ⚠️ Requires model download (5GB)
- ⚠️ GPU recommended for speed
- ⚠️ Slightly less accurate than Gemini for complex medical analysis
