# 🏗️ SYSTEM ARCHITECTURE - Complete Breakdown

## 📋 Table of Contents
1. [High-Level Overview](#high-level-overview)
2. [Component Architecture](#component-architecture)
3. [Data Flow](#data-flow)
4. [Processing Pipeline](#processing-pipeline)
5. [Database Schema](#database-schema)
6. [Technology Stack](#technology-stack)

---

## 🎯 High-Level Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                           │
│  (Streamlit Web App / Jupyter Notebook / Python Script)    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              MEDICAL PROCESSING PIPELINE                    │
│  (Orchestrates all components, manages workflow)            │
└─────┬────────────┬─────────────┬──────────────┬────────────┘
      │            │             │              │
      ▼            ▼             ▼              ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
│ Document │ │   AI     │ │ Database │ │Visualizations│
│Processor │ │Extractor │ │ Manager  │ │   Engine     │
│ (Docling)│ │ (Gemini) │ │ (SQLite) │ │ (Matplotlib) │
└──────────┘ └──────────┘ └──────────┘ └──────────────┘
     │            │             │              │
     └────────────┴─────────────┴──────────────┘
                     │
                     ▼
          ┌──────────────────┐
          │  OUTPUT FORMATS  │
          │ Excel/CSV/JSON   │
          │   Dashboards     │
          └──────────────────┘
```

---

## 🧩 Component Architecture

### **1. USER INTERFACE LAYER**

```
┌─────────────────────────────────────────────────────────────┐
│                  THREE INTERFACE OPTIONS                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐│
│  │   Streamlit     │  │     Jupyter     │  │   Python    ││
│  │   Web App       │  │    Notebook     │  │   Script    ││
│  ├─────────────────┤  ├─────────────────┤  ├─────────────┤│
│  │• Drag & Drop    │  │• Step-by-step   │  │• Direct API ││
│  │• Interactive    │  │• Custom analysis│  │• Automation ││
│  │• Real-time UI   │  │• Exploratory    │  │• Batch jobs ││
│  │• No coding      │  │• Visual output  │  │• Integration││
│  └─────────────────┘  └─────────────────┘  └─────────────┘│
│                                                             │
│  All use same backend: MedicalProcessingPipeline           │
└─────────────────────────────────────────────────────────────┘
```

**Files:**
- `medical_web_app.py` - Streamlit interface
- `Medical_Document_Upload.ipynb` - Jupyter notebook
- `quick_start_demo.py` - CLI script

---

### **2. PROCESSING PIPELINE** (Brain of the System)

```python
class MedicalProcessingPipeline:
    """
    Central orchestrator - coordinates all components
    """
    
    def __init__(api_key, db_path):
        self.db = MedicalDatabase()          # Database manager
        self.doc_processor = DocumentProcessor()  # OCR engine
        self.ai_extractor = MedicalDataExtractor()  # AI analyzer
        self.visualizer = MedicalVisualizer()  # Chart generator
    
    def process_single_document(file_path):
        # Step 1: Extract text (OCR)
        # Step 2: AI analysis (structure data)
        # Step 3: Store in database
        # Step 4: Generate visualizations
        return patient_id
```

**Responsibilities:**
1. **Initialization** - Set up all components
2. **Orchestration** - Call components in correct order
3. **Error Handling** - Manage failures gracefully
4. **Data Flow** - Pass data between components

---

### **3. DOCUMENT PROCESSOR** (OCR Engine)

```
┌─────────────────────────────────────────────────────────────┐
│               DOCUMENT PROCESSOR (Docling)                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  INPUT: PDF/Image → OUTPUT: Structured Text                │
│                                                             │
│  ┌─────────────┐      ┌──────────────┐      ┌───────────┐ │
│  │  PDF/Image  │  →   │ Docling OCR  │  →   │   Text    │ │
│  │   Upload    │      │  Processing  │      │  + Tables │ │
│  └─────────────┘      └──────────────┘      └───────────┘ │
│                                                             │
│  Internal Steps:                                           │
│  1. Load document (PyMuPDF/PIL)                           │
│  2. Detect layout (AI models)                              │
│  3. Run OCR (extract text from images)                     │
│  4. Detect tables (AI table detection)                     │
│  5. Extract images (if present)                            │
│  6. Combine into markdown format                           │
│                                                             │
│  Technologies:                                              │
│  • Docling (IBM's document AI)                            │
│  • PyMuPDF (PDF rendering)                                │
│  • PIL/Pillow (Image handling)                            │
│  • Deep learning models (OCR, layout analysis)            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Code Location:** Lines 212-312 in `medical_document_processor.py`

**Process:**
```python
def process_document(file_path):
    # 1. Initialize Docling converter
    converter = DocumentConverter()
    
    # 2. Convert document
    result = converter.convert(file_path)
    
    # 3. Extract text
    text = result.document.export_to_markdown()
    
    # 4. Extract tables
    tables = [table.export_to_dataframe() 
              for table in result.document.tables]
    
    # 5. Return structured data
    return {
        'text': text,
        'tables': tables,
        'num_pages': len(result.document.pages)
    }
```

**AI Models Used:**
1. **Layout Detection Model** - Identifies page structure
2. **OCR Model** - Reads text from images
3. **Table Detection Model** - Finds and extracts tables

**First Run:**
- Downloads models (~500MB-1GB)
- Stores in `~/.cache/huggingface/`
- Subsequent runs use cached models

---

### **4. AI EXTRACTOR** (Gemini AI)

```
┌─────────────────────────────────────────────────────────────┐
│            AI DATA EXTRACTOR (Google Gemini)                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  INPUT: Raw Text → OUTPUT: Structured JSON Data            │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐ │
│  │  Raw Text    │ →  │  Gemini AI   │ →  │ Structured   │ │
│  │ (from OCR)   │    │  Analysis    │    │    JSON      │ │
│  └──────────────┘    └──────────────┘    └──────────────┘ │
│                                                             │
│  What Gemini Does:                                         │
│  1. Reads entire document text                             │
│  2. Identifies patient information                         │
│  3. Extracts blood test values                             │
│  4. Finds abnormal values                                  │
│  5. Formats as structured JSON                             │
│                                                             │
│  Example Input (raw text):                                 │
│  "Patient Name: John Smith, Age: 45                       │
│   Hemoglobin: 14.2 g/dL                                   │
│   Glucose: 105 mg/dL..."                                  │
│                                                             │
│  Example Output (structured JSON):                         │
│  {                                                         │
│    "patient_info": {                                       │
│      "name": "John Smith",                                │
│      "age": 45                                            │
│    },                                                      │
│    "blood_test_results": {                                │
│      "hemoglobin": 14.2,                                  │
│      "glucose": 105                                       │
│    }                                                       │
│  }                                                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Code Location:** Lines 318-418 in `medical_document_processor.py`

**The Prompt (Simplified):**
```python
prompt = f"""
You are a medical data extraction AI.

Extract from this document:
{extracted_text}

Return as JSON:
{{
  "patient_info": {{
    "name": "...",
    "age": X
  }},
  "blood_test_results": {{
    "hemoglobin": X.X,
    "glucose": X.X
  }}
}}
"""

response = gemini_model.generate_content(prompt)
data = json.loads(response.text)
```

**Why Gemini?**
- Understands medical terminology
- Handles various document formats
- Extracts numerical values accurately
- Identifies abnormal findings
- Works with multiple languages

---

### **5. DATABASE MANAGER** (SQLite)

```
┌─────────────────────────────────────────────────────────────┐
│               DATABASE MANAGER (SQLite)                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Three Tables:                                              │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │             PATIENTS TABLE                          │   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ patient_id │ name │ age │ gender │ contact │ date  │   │
│  └─────────────────────────────────────────────────────┘   │
│                      │                                      │
│                      │ (one-to-many)                        │
│                      ▼                                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           BLOOD_TESTS TABLE                         │   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ test_id │ patient_id │ test_date │ hemoglobin │    │   │
│  │ glucose │ cholesterol │ wbc │ rbc │ platelets │    │   │
│  └─────────────────────────────────────────────────────┘   │
│                      │                                      │
│                      │ (one-to-many)                        │
│                      ▼                                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │            DOCUMENTS TABLE                          │   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ doc_id │ patient_id │ file_name │ file_path │      │   │
│  │ processed_text │ upload_date                       │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Operations:                                                │
│  • insert_patient()       - Add new patient                │
│  • insert_blood_test()    - Add test results              │
│  • get_all_patients()     - Query all patients            │
│  • get_patient_tests()    - Get patient's test history    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Code Location:** Lines 59-207 in `medical_document_processor.py`

**Thread-Safe Design:**
```python
def get_connection(self):
    # Create new connection per thread
    # Solves Streamlit multi-threading issue
    return sqlite3.connect(self.db_path, 
                          check_same_thread=False)
```

**Database File:**
- `medical_data.db` (SQLite database file)
- Portable - single file contains everything
- No server needed
- Can be copied/backed up easily

---

### **6. VISUALIZATION ENGINE** (Matplotlib/Seaborn)

```
┌─────────────────────────────────────────────────────────────┐
│          VISUALIZATION ENGINE (Charts & Dashboards)         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  INPUT: Database Data → OUTPUT: Beautiful Charts           │
│                                                             │
│  Individual Patient Dashboard:                             │
│  ┌─────────────┬─────────────┬─────────────┐              │
│  │ Hemoglobin  │   Glucose   │Blood Counts │              │
│  │   Trend     │    Trend    │  Bar Chart  │              │
│  ├─────────────┼─────────────┼─────────────┤              │
│  │   Lipid     │   Liver     │  Parameter  │              │
│  │  Profile    │  Function   │  Heatmap    │              │
│  └─────────────┴─────────────┴─────────────┘              │
│                                                             │
│  Population Analytics:                                      │
│  ┌─────────────┬─────────────┬─────────────┐              │
│  │    Age      │   Gender    │  Parameter  │              │
│  │Distribution │Distribution │Distributions│              │
│  ├─────────────┼─────────────┼─────────────┤              │
│  │  Abnormal   │Correlations │   Trends    │              │
│  │   Values    │   Heatmap   │  Over Time  │              │
│  └─────────────┴─────────────┴─────────────┘              │
│                                                             │
│  Technologies:                                              │
│  • Matplotlib - Core plotting                              │
│  • Seaborn - Statistical visualizations                    │
│  • Pandas - Data manipulation                              │
│  • NumPy - Numerical operations                            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Code Location:** Lines 425-690 in `medical_document_processor.py`

**Chart Types:**
1. **Line Charts** - Trends over time
2. **Bar Charts** - Comparisons
3. **Heatmaps** - Correlations
4. **Box Plots** - Distributions
5. **Pie Charts** - Proportions

---

## 🔄 Complete Data Flow (Step-by-Step)

```
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: USER UPLOADS DOCUMENT                             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
            User selects file
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: FILE VALIDATION                                   │
├─────────────────────────────────────────────────────────────┤
│  • Check file exists                                        │
│  • Verify file type (PDF/JPG/PNG)                          │
│  • Check file size                                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: DOCUMENT PROCESSING (Docling OCR)                 │
├─────────────────────────────────────────────────────────────┤
│  INPUT:  blood_report.pdf (2MB file)                       │
│                                                             │
│  Process:                                                   │
│  1. Load PDF → PyMuPDF opens file                         │
│  2. Detect layout → AI analyzes page structure            │
│  3. Run OCR → Extract text from each page                 │
│  4. Find tables → AI detects table structures             │
│  5. Combine → Markdown formatted text                     │
│                                                             │
│  OUTPUT: {                                                  │
│    'text': "Patient Name: John Smith\nAge: 45...",        │
│    'tables': [DataFrame1, DataFrame2],                    │
│    'num_pages': 2,                                         │
│    'success': True                                         │
│  }                                                          │
│                                                             │
│  Time: ~20-30 seconds                                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: AI EXTRACTION (Gemini)                           │
├─────────────────────────────────────────────────────────────┤
│  INPUT:  Raw text from OCR                                 │
│          "Patient Name: John Smith, Age: 45..."            │
│                                                             │
│  Process:                                                   │
│  1. Send to Gemini API → Text transmitted to Google       │
│  2. AI Analysis → Gemini reads and understands            │
│  3. Data Structuring → Converts to JSON format            │
│  4. Validation → Checks for completeness                  │
│                                                             │
│  OUTPUT: {                                                  │
│    'patient_info': {                                       │
│      'name': 'John Smith',                                │
│      'age': 45,                                            │
│      'gender': 'M'                                         │
│    },                                                       │
│    'blood_test_results': {                                │
│      'hemoglobin': 14.2,                                  │
│      'glucose': 105,                                       │
│      'cholesterol': 185                                   │
│    }                                                        │
│  }                                                          │
│                                                             │
│  Time: ~10-15 seconds                                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: DATABASE STORAGE (SQLite)                         │
├─────────────────────────────────────────────────────────────┤
│  INPUT:  Structured JSON data from Gemini                  │
│                                                             │
│  Process:                                                   │
│  1. Create patient record                                  │
│     INSERT INTO patients (name, age, gender)              │
│     VALUES ('John Smith', 45, 'M')                        │
│     → Returns patient_id = 1                               │
│                                                             │
│  2. Store blood test results                               │
│     INSERT INTO blood_tests (patient_id, hemoglobin...)   │
│     VALUES (1, 14.2, 105, 185...)                         │
│     → Returns test_id = 1                                  │
│                                                             │
│  3. Save document metadata                                 │
│     INSERT INTO documents (patient_id, file_name...)      │
│     VALUES (1, 'blood_report.pdf', ...)                   │
│     → Returns doc_id = 1                                   │
│                                                             │
│  OUTPUT: patient_id = 1                                     │
│                                                             │
│  Time: ~1-2 seconds                                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 6: VISUALIZATION (Matplotlib)                        │
├─────────────────────────────────────────────────────────────┤
│  INPUT:  patient_id = 1                                     │
│                                                             │
│  Process:                                                   │
│  1. Query database                                         │
│     SELECT * FROM blood_tests WHERE patient_id = 1        │
│                                                             │
│  2. Create charts                                          │
│     • Hemoglobin trend line chart                         │
│     • Glucose monitoring chart                            │
│     • Blood counts bar chart                              │
│     • Parameter heatmap                                    │
│                                                             │
│  3. Render dashboard                                       │
│     Matplotlib generates 3x3 grid of charts               │
│                                                             │
│  OUTPUT: Display to user (Streamlit/Jupyter)               │
│                                                             │
│  Time: ~5-10 seconds                                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 7: USER SEES RESULTS                                 │
├─────────────────────────────────────────────────────────────┤
│  • Patient profile displayed                               │
│  • Blood test values shown                                 │
│  • Charts rendered                                          │
│  • Abnormal values highlighted                             │
│  • Export options available                                │
└─────────────────────────────────────────────────────────────┘

TOTAL TIME: ~40-60 seconds
```

---

## 🔁 Detailed Processing Example

### **Example: Processing "John_Smith_Blood_Report.pdf"**

```
TIME: 00:00 | User uploads file
              ↓
TIME: 00:01 | Streamlit receives upload
              ↓
TIME: 00:02 | Pipeline.process_single_document() called
              ↓
TIME: 00:03 | DocumentProcessor initialized
              ↓ AI models already cached ✓
              ↓
TIME: 00:05 | Docling starts OCR
              ├→ Page 1: Layout detection (2s)
              ├→ Page 1: OCR processing (5s)
              ├→ Page 2: Layout detection (2s)
              └→ Page 2: OCR processing (5s)
              ↓
TIME: 00:19 | OCR complete
              │ Extracted: 2,450 characters
              │ Found: 1 table (10 rows × 3 cols)
              ↓
TIME: 00:20 | Send to Gemini AI
              ↓ (network latency 1s)
              ↓
TIME: 00:21 | Gemini analyzing...
              ├→ Reading document
              ├→ Identifying patient: "John Smith"
              ├→ Extracting values:
              │  • Hemoglobin: 14.2 g/dL
              │  • Glucose: 105 mg/dL (HIGH)
              │  • Cholesterol: 185 mg/dL
              │  • WBC: 7,500 cells/μL
              └→ Formatting as JSON
              ↓
TIME: 00:33 | Gemini returns results
              ↓
TIME: 00:34 | Database operations
              ├→ INSERT patient (patient_id=1)
              ├→ INSERT blood_test (test_id=1)
              └→ INSERT document (doc_id=1)
              ↓
TIME: 00:35 | Query for visualization
              ├→ SELECT * FROM blood_tests WHERE patient_id=1
              ↓
TIME: 00:36 | Generate charts
              ├→ Create figure (3×3 grid)
              ├→ Plot hemoglobin trend
              ├→ Plot glucose levels
              ├→ Generate bar charts
              ├→ Create heatmap
              └→ Render to display
              ↓
TIME: 00:44 | Display to user
              ✅ COMPLETE!

BREAKDOWN:
- OCR: 17s (42%)
- AI: 13s (32%)
- Database: 1s (2%)
- Visualization: 9s (22%)
- Overhead: 1s (2%)

TOTAL: 41 seconds
```

---

## 🗃️ Database Schema (Detailed)

```sql
-- PATIENTS TABLE
CREATE TABLE patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    contact TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- BLOOD_TESTS TABLE
CREATE TABLE blood_tests (
    test_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    test_date DATE,
    hemoglobin REAL,          -- g/dL
    wbc_count REAL,           -- ×10³/μL
    rbc_count REAL,           -- ×10⁶/μL
    platelet_count REAL,      -- ×10³/μL
    glucose REAL,             -- mg/dL
    cholesterol REAL,         -- mg/dL
    triglycerides REAL,       -- mg/dL
    creatinine REAL,          -- mg/dL
    alt_sgpt REAL,            -- U/L
    ast_sgot REAL,            -- U/L
    uploaded_file TEXT,
    raw_data TEXT,            -- JSON dump
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

-- DOCUMENTS TABLE
CREATE TABLE documents (
    doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    file_name TEXT,
    file_type TEXT,
    file_path TEXT,
    processed_text TEXT,      -- Full OCR text
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);
```

**Relationships:**
```
patients (1) ──→ (many) blood_tests
    │
    └──→ (many) documents
```

**Example Queries:**

```sql
-- Get all tests for a patient
SELECT * FROM blood_tests 
WHERE patient_id = 1 
ORDER BY test_date DESC;

-- Find high glucose patients
SELECT p.name, bt.glucose 
FROM patients p
JOIN blood_tests bt ON p.patient_id = bt.patient_id
WHERE bt.glucose > 100;

-- Get patient with latest test
SELECT p.name, bt.test_date, bt.hemoglobin
FROM patients p
JOIN blood_tests bt ON p.patient_id = bt.patient_id
ORDER BY bt.created_at DESC
LIMIT 10;
```

---

## 🛠️ Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY LAYERS                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  PRESENTATION LAYER                                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Streamlit 1.28+ | Jupyter Notebook | CLI            │  │
│  └──────────────────────────────────────────────────────┘  │
│                       ↓                                     │
│  APPLICATION LAYER                                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Python 3.8+                                          │  │
│  │ MedicalProcessingPipeline (Custom)                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                       ↓                                     │
│  SERVICE LAYER                                              │
│  ┌─────────────┬────────────┬────────────┬──────────────┐ │
│  │   Docling   │ LangExtract│  Gemini AI │ Matplotlib  │ │
│  │  (IBM OCR)  │  (Google)  │  (Google)  │  Seaborn    │ │
│  │             │ +Source    │            │  Pandas     │ │
│  │             │  Grounding │            │             │ │
│  └─────────────┴────────────┴────────────┴──────────────┘ │
│                       ↓                                     │
│  DATA LAYER                                                 │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ SQLite 3 | JSONL (LangExtract)                      │  │
│  │ PyMuPDF | PIL/Pillow | NumPy                        │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Dependencies:**

```python
# Core Processing
docling>=1.0.0              # OCR and document understanding
google-generativeai>=0.3.0  # AI extraction
langextract>=0.1.0          # Structured extraction with source grounding
pandas>=1.5.0               # Data manipulation

# Visualization
matplotlib>=3.6.0           # Charts
seaborn>=0.12.0            # Statistical plots

# Document Handling
PyMuPDF>=1.23.0            # PDF processing
Pillow>=9.0.0              # Image handling
openpyxl>=3.0.0            # Excel export

# ML/AI
scikit-learn>=1.2.0        # Data preprocessing

# Web Interface
streamlit>=1.28.0          # Web UI

# Built-in (No install needed)
sqlite3                    # Database
json                       # Data parsing
```

---

## 🔧 Configuration & Settings

```python
# medical_document_processor.py

# ═══════════════════════════════════════════════════════════
# CONFIGURATION POINTS
# ═══════════════════════════════════════════════════════════

# 1. GEMINI API
GEMINI_API_KEY = "AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M"
MODEL = "gemini-1.5-flash"  # Fastest model

# 2. DOCLING OCR SETTINGS
pipeline_options.do_ocr = True              # Enable OCR
pipeline_options.do_table_structure = True  # Extract tables
pipeline_options.images_scale = 1.5         # Quality (0.8-2.0)

# 3. DATABASE
db_path = "medical_data.db"  # SQLite file location

# 4. VISUALIZATION
plt.style.use('seaborn-v0_8-darkgrid')  # Chart style
sns.set_palette("husl")                  # Color palette
```

---

## 📊 Performance Characteristics

### **Resource Usage:**

```
Memory:
├─ Idle: ~200MB
├─ Processing: ~1-2GB (Docling models loaded)
└─ Peak: ~2-3GB (Large PDFs with OCR)

CPU:
├─ OCR: 80-100% (single core)
├─ AI: 20-40% (network bound)
└─ Visualization: 30-50%

Disk:
├─ Models cache: ~500MB-1GB (one-time)
├─ Database: ~100KB per patient
└─ Temp files: Cleaned automatically

Network:
└─ Gemini API: ~50KB-500KB per request
```

### **Scalability:**

```
Documents per hour: ~60-90 (sequential)
Concurrent users: 5-10 (Streamlit limitation)
Database capacity: Millions of records
Query performance: Sub-second for <10K records
```

---

## 🎯 Summary

**The system works like this:**

1. **User uploads** document via web/notebook/script
2. **Docling extracts** text using OCR (20-30s)
3. **Gemini AI** structures data into JSON (10-15s)
4. **SQLite stores** everything in database (1-2s)
5. **Matplotlib generates** beautiful charts (5-10s)
6. **User sees** results in ~40-60 seconds

**Key Design Principles:**

✅ **Modular** - Each component is independent
✅ **Extensible** - Easy to add new features
✅ **Robust** - Handles errors gracefully
✅ **Portable** - Single database file
✅ **Fast** - Optimized for speed
✅ **User-friendly** - Multiple interfaces

---

**Total Files:** 10+ Python files, 1 database, multiple notebooks
**Lines of Code:** ~2,000+ lines
**Components:** 7 major classes
**External APIs:** 2 (Docling, Gemini)
**Database Tables:** 3
**Supported Formats:** 5 (PDF, JPG, PNG, JPEG, TIFF)

🚀 **Ready to process medical documents at scale!**
