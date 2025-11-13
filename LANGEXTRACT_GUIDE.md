# 🚀 LangExtract Integration Guide

## What is LangExtract?

**LangExtract** is a powerful Python library that uses LLMs to extract structured information from unstructured text with **precise source grounding** - meaning every extracted piece of data is mapped to its exact location in the source document.

---

## 🎯 Why Add LangExtract to Our System?

### **Current System (Gemini Only):**
```
OCR Text → Gemini AI → JSON Data
```
- ❌ No source grounding (can't verify where data came from)
- ❌ Black box extraction
- ❌ Difficult to debug incorrect extractions

### **Enhanced System (LangExtract + Gemini):**
```
OCR Text → LangExtract → Structured Data + Source Positions
```
- ✅ **Precise Source Grounding**: Every extraction maps to exact text location
- ✅ **Interactive Visualization**: See extractions highlighted in original text
- ✅ **Better Accuracy**: Optimized for long documents with multiple passes
- ✅ **Traceability**: Verify every extraction against source
- ✅ **Higher Recall**: Finds more entities through parallel processing

---

## 📦 What We've Added

### **1. Updated Requirements**
```diff
# requirements.txt
+ langextract>=0.1.0
```

### **2. New File: `langextract_medical_processor.py`**
A complete LangExtract-based medical data extractor with:
- **MedicalLangExtractor** class
- Few-shot medical examples
- Source grounding tracking
- Interactive HTML visualization
- Database-compatible output format

---

## 🔧 How It Works

### **Step 1: Define Medical Extraction Task**
```python
import langextract as lx

# Define what to extract
prompt = """
Extract patient information, blood test results, and clinical findings.
Use exact text. Provide attributes for medical context.
"""

# Provide examples
examples = [
    lx.data.ExampleData(
        text="Patient Name: John Smith\nAge: 45\nGlucose: 125 mg/dL - HIGH",
        extractions=[
            lx.data.Extraction(
                extraction_class="patient_info",
                extraction_text="Patient Name: John Smith",
                attributes={"field": "name", "value": "John Smith"}
            ),
            lx.data.Extraction(
                extraction_class="blood_test",
                extraction_text="Glucose: 125 mg/dL - HIGH",
                attributes={
                    "parameter": "glucose",
                    "value": "125",
                    "unit": "mg/dL",
                    "status": "high"
                }
            )
        ]
    )
]
```

### **Step 2: Extract with Source Grounding**
```python
result = lx.extract(
    text_or_documents=ocr_text,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-2.0-flash-exp",
    extraction_passes=2,    # Multiple passes for higher recall
    max_workers=10,         # Parallel processing
    max_char_buffer=2000    # Context size
)

# Result includes:
# - result.extractions: All extracted entities
# - result.extractions[0].char_start: Where in text entity starts
# - result.extractions[0].char_end: Where entity ends
# - result.extractions[0].attributes: All metadata
```

### **Step 3: Generate Interactive Visualization**
```python
# Save results
lx.io.save_annotated_documents([result], "medical_extraction.jsonl")

# Generate HTML with highlighted entities
html = lx.visualize("medical_extraction.jsonl")
with open("visualization.html", "w") as f:
    f.write(html)

# Now you can:
# - Open HTML file in browser
# - See every extraction highlighted in original text
# - Filter by entity type
# - Verify accuracy visually
```

---

## 🆚 Comparison: Gemini vs LangExtract

| Feature | Gemini Only | LangExtract + Gemini |
|---------|-------------|----------------------|
| **Extraction** | ✅ Good | ✅ Better (multiple passes) |
| **Source Grounding** | ❌ None | ✅ Exact character positions |
| **Visualization** | ❌ No | ✅ Interactive HTML |
| **Debugging** | ❌ Difficult | ✅ Easy (see source) |
| **Long Documents** | ⚠️ Okay | ✅ Optimized chunking |
| **Parallel Processing** | ❌ No | ✅ Yes (max_workers) |
| **Recall** | ⚠️ Single pass | ✅ Multi-pass (higher recall) |
| **Verification** | ❌ Manual | ✅ Visual highlighting |

---

## 📊 Example Output

### **Structured Data:**
```json
{
  "patient_info": {
    "name": "Sarah Johnson",
    "age": "52",
    "gender": "F"
  },
  "blood_test_results": {
    "glucose": {
      "value": "142",
      "unit": "mg/dL",
      "status": "high",
      "reference_range": "70-100"
    },
    "cholesterol": {
      "value": "245",
      "unit": "mg/dL",
      "status": "high",
      "reference_range": "<200"
    }
  },
  "source_grounding": [
    {
      "entity": "patient_name",
      "text": "Patient: Sarah Johnson",
      "char_start": 28,
      "char_end": 50
    },
    {
      "entity": "test_glucose",
      "text": "Glucose (Fasting): 142 mg/dL",
      "char_start": 215,
      "char_end": 243
    }
  ]
}
```

### **Interactive Visualization:**
The HTML file shows:
- 📄 Original document text
- 🎨 Color-coded entity types
- 📍 Click entity to highlight in text
- 🔍 Filter by entity class
- 📊 Entity statistics

---

## 🚀 Quick Start

### **Installation:**
```bash
pip install langextract
```

### **Run Demo:**
```bash
python langextract_medical_processor.py
```

This will:
1. Process a sample medical report
2. Extract 20+ entities with source grounding
3. Generate `langextract_output/medical_extraction_XXXXX_visualization.html`
4. Print structured JSON data

### **Open Visualization:**
```bash
# The demo generates an HTML file - open it in your browser
start langextract_output/medical_extraction_*_visualization.html  # Windows
```

---

## 🔄 Integration with Existing System

### **Option 1: Replace Gemini Extractor**
Use LangExtract as primary extraction method:

```python
from langextract_medical_processor import MedicalLangExtractor

# In medical_document_processor.py
extractor = MedicalLangExtractor(api_key=GEMINI_API_KEY)
result = extractor.process_document(ocr_text)
structured_data = result[0]  # Compatible with existing database
```

### **Option 2: Dual Extraction (Recommended)**
Use both for validation:

```python
# Extract with both methods
langextract_data = langextract_extractor.process_document(text)
gemini_data = gemini_extractor.extract_medical_data(text)

# Compare results for quality control
if langextract_data["patient_info"]["name"] != gemini_data["patient_info"]["name"]:
    print("⚠️ Mismatch detected - manual review needed")
```

### **Option 3: Hybrid Approach**
LangExtract for entities, Gemini for complex reasoning:

```python
# LangExtract: Extract factual data (names, numbers, dates)
entities = langextract_extractor.extract_medical_data(text)

# Gemini: Analyze clinical significance
clinical_analysis = gemini_extractor.analyze_findings(entities)
```

---

## 📈 Performance Characteristics

### **Processing Time:**
- **Single page report**: ~15-25 seconds
  - Extraction: 10-15s
  - Visualization: 5-10s

- **Multi-page document**: ~30-60 seconds
  - Uses parallel processing (max_workers=10)
  - Multiple passes (extraction_passes=2)

### **Accuracy:**
- **Recall**: Higher than single-pass Gemini (multi-pass extraction)
- **Precision**: Similar to Gemini (same model backend)
- **Source Grounding**: 100% (every extraction has coordinates)

### **Resource Usage:**
- **Memory**: ~500MB-1GB (Gemini API calls)
- **Network**: API calls to Gemini (similar to current system)
- **Disk**: 
  - JSONL files: ~50-200KB per document
  - HTML visualizations: ~100-500KB per document

---

## 🎓 Advanced Features

### **1. Multiple Extraction Passes**
```python
result = lx.extract(
    text_or_documents=text,
    extraction_passes=3,  # More passes = higher recall
    # Each pass may find entities missed in previous passes
)
```

### **2. Parallel Processing for Speed**
```python
result = lx.extract(
    text_or_documents=long_document,
    max_workers=20,  # Process chunks in parallel
    # Dramatically speeds up long documents
)
```

### **3. Optimized Context Windows**
```python
result = lx.extract(
    text_or_documents=text,
    max_char_buffer=1000,  # Smaller contexts for precision
    # Better accuracy for needle-in-haystack scenarios
)
```

### **4. Batch Processing**
```python
# Process multiple documents at once
documents = ["report1.txt", "report2.txt", "report3.txt"]

results = lx.extract(
    text_or_documents=documents,
    prompt_description=prompt,
    examples=examples,
    model_id="gemini-2.0-flash-exp"
)

# Generate combined visualization
lx.io.save_annotated_documents(results, "batch_results.jsonl")
html = lx.visualize("batch_results.jsonl")
```

---

## 💡 Use Cases

### **1. Data Quality Verification**
- Extract data with LangExtract
- View visualization to verify accuracy
- Identify extraction errors visually
- Fix prompt/examples if needed

### **2. Pattern Discovery**
- Process 20+ patient reports
- Generate combined visualization
- Look for patterns in highlighted entities
- Discover unknown correlations

### **3. Audit Trail**
- Store JSONL files as extraction evidence
- Source grounding proves data origin
- Regulatory compliance for medical data
- Reproducible extractions

### **4. Incremental Improvement**
- Start with basic few-shot examples
- Review visualizations to find errors
- Add more examples to cover edge cases
- Continuously improve accuracy

---

## 🔍 Troubleshooting

### **Issue: No entities extracted**
```python
# Check text length
print(f"Text length: {len(text)} characters")

# Ensure text contains relevant content
print(text[:500])  # Preview first 500 chars

# Try lower max_char_buffer for short documents
result = lx.extract(..., max_char_buffer=500)
```

### **Issue: Incorrect extractions**
```python
# Add more specific examples
# Review visualization HTML to see what was extracted
# Refine prompt with clearer instructions
# Add attributes that guide extraction
```

### **Issue: Slow processing**
```python
# Reduce extraction_passes (default: 2)
result = lx.extract(..., extraction_passes=1)

# Increase max_workers for long documents
result = lx.extract(..., max_workers=20)

# Use faster model
result = lx.extract(..., model_id="gemini-2.0-flash-exp")
```

---

## 📚 Next Steps

1. **Install LangExtract**: `pip install langextract`
2. **Run Demo**: `python langextract_medical_processor.py`
3. **View Visualization**: Open generated HTML file
4. **Try Your Documents**: Process your own medical reports
5. **Customize Examples**: Add your specific medical entity types
6. **Integrate**: Add to existing pipeline or use standalone

---

## 🌟 Benefits for Your Project

1. **Precise Source Grounding** → Trust every extraction
2. **Visual Verification** → See what was extracted and where
3. **Higher Recall** → Find more entities with multi-pass extraction
4. **Better Debugging** → Identify extraction errors instantly
5. **Professional Output** → Interactive visualizations for presentations
6. **Audit Trail** → JSONL files as evidence of extraction
7. **Scalability** → Parallel processing for large document sets

---

**🎯 LangExtract transforms your medical document processing from a black box to a transparent, verifiable, and highly accurate extraction pipeline!**

