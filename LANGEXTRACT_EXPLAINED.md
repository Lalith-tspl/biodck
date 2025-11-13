# 🔍 LANGEXTRACT EXPLAINED: Purpose & Usage in Your Project

## 🎯 Quick Answer

**LangExtract is an ALTERNATIVE extraction method** - it's an optional second way to extract medical data from documents. It's **NOT used by default** but provides **source grounding** (tells you exactly where in the document each piece of data came from).

---

## 🔄 LangExtract vs Your Default Pipeline

### **DEFAULT PIPELINE (Currently Used)**
```
PDF → Docling OCR → Gemini AI → JSON → Database
         ↑
    IBM RapidOCR
    (single pass)
    No source locations
```

**Pros:**
- ✅ Fast (20-40 seconds)
- ✅ Simple 
- ✅ Works for most reports
- ✅ Already integrated and tested

**Cons:**
- ❌ Doesn't track where data came from in original document
- ❌ Can't highlight which page/line had the data
- ❌ Limited for multi-pass extraction

---

### **LANGEXTRACT PIPELINE (Alternative)**
```
PDF → Docling OCR → LangExtract (uses Gemini internally)
                   ↓
              Multi-pass extraction
              + Source grounding
              + Exact char positions
                   ↓
              Structured data + Location info
                   ↓
              Database
```

**Pros:**
- ✅ **Source grounding** - knows exactly where data came from
- ✅ Multi-pass extraction for better recall
- ✅ Parallel processing (faster for large docs)
- ✅ Tracks char_start/char_end positions
- ✅ Can highlight findings in original document

**Cons:**
- ❌ More API calls = higher cost
- ❌ Slower (more extraction passes)
- ❌ More complex setup
- ❌ Only for special cases

---

## 📁 Where LangExtract is in Your Project

**File:** `langextract_medical_processor.py` (427 lines)

**Class:** `MedicalLangExtractor`

**Key methods:**
```
MedicalLangExtractor
├── __init__() - Initialize with API key
├── _create_medical_prompt() - Define what to extract
├── _create_medical_examples() - Show examples (few-shot learning)
├── extract_medical_data() - Main extraction method
├── convert_to_structured_data() - Convert to database format
└── save_results_with_grounding() - Save with source locations
```

---

## 🧠 How LangExtract Works (3-Step Process)

### **STEP 1: Define What to Extract (Prompt + Examples)**

```python
# The prompt tells Gemini what to look for
prompt = """
Extract patient information, blood test results, and clinical findings.
Use exact text for extractions. Do not paraphrase or overlap entities.
"""

# Examples show Gemini HOW to extract
examples = [
    ExampleData(
        text="Patient Name: John Smith\nAge: 45 years",
        extractions=[
            Extraction(
                extraction_class="patient_info",
                extraction_text="Patient Name: John Smith",
                attributes={"field": "name", "value": "John Smith"}
            ),
            Extraction(
                extraction_class="patient_info",
                extraction_text="Age: 45 years",
                attributes={"field": "age", "value": "45"}
            )
        ]
    )
]
```

**Why examples?** 
- Few-shot learning: Gemini learns from examples
- More accurate than just a prompt
- Tells Gemini the exact format you want

---

### **STEP 2: Extract with Source Grounding**

```python
# Call LangExtract (which internally uses Gemini)
result = lx.extract(
    text_or_documents=extracted_text,      # From Docling
    prompt_description=prompt,              # What to extract
    examples=examples,                      # How to extract (examples)
    model_id="gemini-2.5-flash",           # Uses Gemini internally!
    extraction_passes=2,                    # Try twice for better results
    max_workers=10,                         # Parallel extraction
    max_char_buffer=2000                    # Chunk size
)
```

**What LangExtract does internally:**
1. Splits text into chunks (max 2000 chars)
2. For each chunk, calls Gemini API with prompt + examples
3. Tracks exact char position of each extraction (char_start, char_end)
4. Merges results and deduplicates
5. Returns AnnotatedDocument with source grounding

**Returns:**
```python
result.extractions = [
    Extraction(
        extraction_class="patient_info",
        extraction_text="John Smith",
        attributes={"field": "name", "value": "John Smith"},
        char_start=50,      # ← Position in original text
        char_end=70         # ← Position in original text
    ),
    # ... more extractions with char positions
]
```

---

### **STEP 3: Convert to Database Format**

```python
# Convert LangExtract output to your database schema
structured_data = extractor.convert_to_structured_data(result)

# Result:
{
    "patient_info": {
        "name": "John Smith",
        "age": "45",
        "gender": "M"
    },
    "blood_test_results": {
        "hemoglobin": 14.2,
        "glucose": 125,
        "cholesterol": 185
    },
    "clinical_findings": [
        "Elevated fasting glucose - HIGH"
    ],
    "source_grounding": [
        {
            "entity": "patient_name",
            "text": "Patient Name: John Smith",
            "char_start": 50,
            "char_end": 70
        },
        # ... more with exact positions
    ]
}
```

---

## 🎯 When to Use LangExtract vs Default Pipeline

| Situation | Use Default (Gemini) | Use LangExtract |
|-----------|----------------------|-----------------|
| **Simple blood test (1-2 pages)** | ✅ YES | ❌ Overkill |
| **Need to highlight findings in PDF** | ❌ Can't do it | ✅ YES |
| **Complex multi-page report with tables** | ⚠️ Maybe | ✅ Better |
| **Want exact source locations** | ❌ Don't get it | ✅ YES |
| **Cost is critical** | ✅ Cheaper | ❌ More API calls |
| **Speed is critical** | ✅ Faster | ❌ Slower (more passes) |
| **Need grounded AI explanations** | ❌ Can't quote source | ✅ Can cite exact line |
| **Standard 2-3 page blood reports** | ✅ Perfect | ❌ Not needed |

---

## 💡 Key Insight: LangExtract = Gemini Wrapper

**Important:** LangExtract itself **uses Gemini internally**!

```
Your Code
    ↓
LangExtract (lx.extract)
    ↓
    ├─ Chunks the text
    ├─ Calls Gemini for each chunk
    ├─ Tracks char positions
    ├─ Deduplicates results
    └─ Returns grounded extractions
    ↓
Structured Data with Source Locations
```

So LangExtract **doesn't replace Gemini** — it **enhances Gemini** by:
1. **Handling chunking automatically**
2. **Tracking source locations**
3. **Running multi-pass extraction**
4. **Parallelizing API calls**

---

## 📊 Comparison Table

| Feature | Default (Docling → Gemini) | LangExtract |
|---------|----------------------------|-------------|
| **OCR** | Docling (IBM RapidOCR) | Docling (IBM RapidOCR) |
| **AI Model** | Gemini 2.5 Flash | Gemini via LangExtract |
| **Extraction** | Single prompt call | Multi-pass + chunking |
| **Source tracking** | ❌ No | ✅ Yes (char positions) |
| **Speed** | ~20-40s | ~40-60s |
| **API Calls per doc** | 1 call | 10-20+ calls (chunked) |
| **Cost per doc** | ~$0.01 | ~$0.05-0.10 |
| **Accuracy** | Good | Better |
| **Parallelization** | ❌ No | ✅ Yes (max_workers=10) |
| **Few-shot learning** | ✅ Possible | ✅ Built-in |
| **Highlight capability** | ❌ No | ✅ Yes (from char positions) |

---

## 🔧 How LangExtract is Implemented in Your Project

### **File: `langextract_medical_processor.py`**

**Initialization:**
```python
extractor = MedicalLangExtractor(
    api_key="your_gemini_key",
    model_id="gemini-2.5-flash"  # Uses Gemini internally
)
```

**Define extraction task:**
```python
# 1. Create prompt describing what to extract
prompt = extractor._create_medical_prompt()

# 2. Create few-shot examples showing HOW to extract
examples = extractor._create_medical_examples()

# 3. These are passed to lx.extract()
```

**Extract data:**
```python
# From Docling OCR text
extracted_text = "Patient Name: John Smith\nAge: 45..."

# Call LangExtract
result = extractor.extract_medical_data(
    text=extracted_text,
    extraction_passes=2,      # Try twice
    max_workers=10,           # Parallel workers
    max_char_buffer=2000      # Chunk size
)

# Result has source grounding
for extraction in result.extractions:
    print(f"Found: {extraction.extraction_text}")
    print(f"  Position in document: chars {extraction.char_start}-{extraction.char_end}")
```

**Convert to database format:**
```python
structured_data = extractor.convert_to_structured_data(result)

# Now includes source grounding
structured_data["source_grounding"] = [
    {
        "entity": "patient_name",
        "text": "John Smith",
        "char_start": 50,
        "char_end": 70
    },
    # ...
]
```

**Save with grounding info:**
```python
extractor.save_results_with_grounding(
    result=result,
    patient_id=1,
    output_file="patient_1_grounded_extractions.json"
)
```

---

## 🚀 Example: Using LangExtract in Your System

### **Current (Default Pipeline):**
```python
# medical_document_processor.py
from medical_document_processor import MedicalProcessingPipeline

pipeline = MedicalProcessingPipeline()
patient_id = pipeline.process_single_document("blood_test.pdf")
# Uses: Docling → Gemini (single call) → Database
```

### **Alternative (With LangExtract):**
```python
# medical_document_processor.py
from langextract_medical_processor import MedicalLangExtractor

# 1. Extract with Docling
converter = DocumentConverter()
result = converter.convert_single("blood_test.pdf")
text = result.document.export_to_markdown()

# 2. Extract with LangExtract (uses Gemini internally)
extractor = MedicalLangExtractor(api_key=GEMINI_API_KEY)
lx_result = extractor.extract_medical_data(text)
structured_data = extractor.convert_to_structured_data(lx_result)

# 3. Now structured_data has source grounding!
# Can highlight findings in original PDF with exact positions

# 4. Save to database (same as default)
patient_id = db.insert_patient(structured_data["patient_info"])
```

---

## 🎯 Why LangExtract is in Your Project

**Original User Request:** "Use Docling, LangExtract, and Gemini API"

So the project includes both:
1. **Default pipeline** - Simple, fast, for typical blood tests
2. **LangExtract pipeline** - Advanced, with source grounding, for complex documents

**LangExtract provides:**
- ✅ Multi-pass extraction (better for complex reports)
- ✅ Exact source positions (can highlight in PDF)
- ✅ Parallel processing (faster for long documents)
- ✅ Deduplication logic (no duplicate entities)
- ✅ Few-shot learning (better accuracy)

---

## ⚡ Performance Impact

| Metric | Default | LangExtract |
|--------|---------|-------------|
| **Processing time** | 20-40s | 40-60s |
| **Gemini API calls** | 1 | 5-15 (depending on document size) |
| **Cost** | ~$0.01 | ~$0.05-0.10 |
| **Accuracy** | Good | Better |
| **Source tracking** | None | Full |

---

## 📌 Current Status in Your Project

**Default Pipeline (ACTIVE):**
- ✅ Fully integrated in `medical_document_processor.py`
- ✅ Being used by `medical_web_app.py`
- ✅ Tested and working

**LangExtract Pipeline (OPTIONAL):**
- ✅ Code exists in `langextract_medical_processor.py`
- ✅ Can be used if you need source grounding
- ⚠️ Not integrated into web app yet
- ⚠️ Would need UI updates to show grounded locations

---

## 🎓 Summary

| Question | Answer |
|----------|--------|
| **What is LangExtract?** | Extraction framework that wraps Gemini with chunking, source tracking, and multi-pass extraction |
| **Does it use Gemini?** | YES - it calls Gemini internally for each chunk |
| **Is it required?** | NO - default pipeline works fine |
| **When to use it?** | When you need exact source locations in document |
| **Is it currently used?** | NO - default pipeline is active |
| **Can I use both?** | YES - can choose per document |
| **Does it cost more?** | YES - more API calls (~5x) |
| **Is it faster?** | NO - adds multi-pass processing |
| **Does it give better results?** | MAYBE - better for complex documents |

---

## ✅ Key Takeaway

**LangExtract = Optional advanced extraction mode**

Think of it like:
- 🚗 **Default pipeline** = Regular car (simple, fast, cheap)
- 🏎️ **LangExtract** = Sports car with GPS (fancy, tracks locations, more expensive)

For typical 2-3 page blood test PDFs, the **default pipeline is perfect**. Use LangExtract only if you need to know exactly which line/page data came from.
