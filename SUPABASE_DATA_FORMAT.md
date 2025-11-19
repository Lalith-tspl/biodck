# 📊 Supabase Data Storage Format

This document explains what data is stored in Supabase and in what format.

---

## ✅ What Gets Stored in Supabase

### 1. **Patient Information**
```json
{
  "patient_id": 1,
  "name": "John Doe",
  "age": 45,
  "gender": "Male",
  "contact": "john@example.com",
  "created_at": "2025-11-17T10:30:00Z",
  "updated_at": "2025-11-17T10:30:00Z"
}
```

### 2. **Blood Test Results**
```json
{
  "test_id": 1,
  "patient_id": 1,
  "test_date": "2025-11-15",
  "hemoglobin": 14.5,
  "wbc_count": 7500,
  "rbc_count": 5.2,
  "platelet_count": 250000,
  "glucose": 95,
  "cholesterol": 180,
  "triglycerides": 120,
  "creatinine": 1.0,
  "alt_sgpt": 25,
  "ast_sgot": 30,
  "uploaded_file": "report_2025_11_15.pdf",
  "raw_data": "{...}",
  "created_at": "2025-11-17T10:30:00Z"
}
```

### 3. **Test Parameters (Dynamic Storage)**
All biomarkers extracted from documents:
```json
{
  "param_id": 1,
  "test_id": 1,
  "parameter_name": "Hemoglobin",
  "normalized_name": "hemoglobin",
  "value": 14.5,
  "value_text": "14.5",
  "unit": "g/dL",
  "ref_min": 13.0,
  "ref_max": 17.0,
  "category": "Hematology",
  "raw_name": "HGB",
  "created_at": "2025-11-17T10:30:00Z"
}
```

**Supported Parameters (50+):**
- Hematology: Hemoglobin, WBC, RBC, Platelets, Hematocrit, MCV, MCH, MCHC
- Metabolic: Glucose, HbA1c, Insulin, C-Peptide
- Lipid Profile: Total Cholesterol, Triglycerides, HDL, LDL, VLDL
- Liver Function: ALT, AST, ALP, Bilirubin, GGT, Albumin, Globulin
- Kidney Function: Creatinine, BUN, Uric Acid, eGFR
- Thyroid: TSH, T3, T4, Free T3, Free T4
- Electrolytes: Sodium, Potassium, Chloride, Calcium, Magnesium
- Vitamins: Vitamin D, B12, Folate, Iron, Ferritin
- And many more...

### 4. **Document Markdown Content**
**Only markdown extracted content is stored, NOT the PDF files!**

```json
{
  "doc_id": 1,
  "patient_id": 1,
  "file_name": "blood_report_2025_11_15.pdf",
  "file_type": "pdf",
  "markdown_content": "# Blood Test Report\n\n## Patient Information\n- Name: John Doe\n- Age: 45\n- Gender: Male\n\n## Test Results\n\n### Hematology\n| Parameter | Value | Unit | Reference Range |\n|-----------|-------|------|----------------|\n| Hemoglobin | 14.5 | g/dL | 13.0-17.0 |\n| WBC Count | 7500 | cells/μL | 4000-11000 |\n\n### Metabolic Panel\n- Glucose: 95 mg/dL (Normal: 70-100)\n- HbA1c: 5.4% (Normal: <5.7%)\n\n## Interpretation\nAll values within normal range.",
  "processed_text": "...",
  "uploaded_at": "2025-11-17T10:30:00Z"
}
```

### 5. **Document Sections (Structured Markdown)**
```json
{
  "section_id": 1,
  "doc_id": 1,
  "section_type": "header",
  "section_level": 1,
  "section_title": "Blood Test Report",
  "markdown_content": "# Blood Test Report",
  "section_order": 0,
  "created_at": "2025-11-17T10:30:00Z"
}
```

**Section Types:**
- `header`: Markdown headers (# ## ###)
- `paragraph`: Text paragraphs
- `table`: Markdown tables
- `list`: Bullet/numbered lists
- `code`: Code blocks

### 6. **Studies**
```json
{
  "study_id": 1,
  "study_name": "Diabetes Treatment Study 2025",
  "description": "Comparing metformin vs lifestyle intervention",
  "disease_type": "Type 2 Diabetes",
  "tags": "diabetes, clinical trial, randomized",
  "hospital": "City General Hospital",
  "doctor_name": "Dr. Jane Smith",
  "start_date": "2025-01-01",
  "end_date": "2025-12-31",
  "created_at": "2025-11-17T10:30:00Z",
  "updated_at": "2025-11-17T10:30:00Z",
  "status": "active"
}
```

### 7. **Study Groups**
```json
{
  "group_id": 1,
  "study_id": 1,
  "group_name": "Control Group",
  "description": "Lifestyle intervention only",
  "color": "#3B82F6",
  "created_at": "2025-11-17T10:30:00Z"
}
```

### 8. **Study Patients (Relationships)**
```json
{
  "id": 1,
  "study_id": 1,
  "patient_id": 1,
  "group_id": 1,
  "added_at": "2025-11-17T10:30:00Z"
}
```

### 9. **Study Analytics (Cached Results)**
```json
{
  "analytics_id": 1,
  "study_id": 1,
  "analysis_type": "correlation",
  "parameters": ["hemoglobin", "glucose", "hba1c"],
  "results": {
    "correlation_matrix": {
      "hemoglobin_glucose": 0.45,
      "hemoglobin_hba1c": 0.32,
      "glucose_hba1c": 0.78
    },
    "p_values": {
      "hemoglobin_glucose": 0.001,
      "hemoglobin_hba1c": 0.05,
      "glucose_hba1c": 0.0001
    }
  },
  "visualization_data": "data:image/png;base64,iVBORw0KGgoAAAANS...",
  "created_at": "2025-11-17T10:30:00Z"
}
```

**Analysis Types:**
- `correlation`: Pearson/Spearman correlation
- `group_comparison`: T-test, ANOVA
- `trend`: Time series analysis
- `outlier`: Outlier detection
- `visualization`: Charts and plots

---

## ❌ What is NOT Stored in Supabase

### 1. **Original PDF Files**
- PDFs are stored locally in `./local_storage/` folder
- Only the extracted markdown content is stored in Supabase

### 2. **Original Image Files**
- Images are stored locally
- Only extracted text/data is stored

### 3. **Binary Data**
- No binary file storage in Supabase
- All data is text/JSON/numbers

---

## 📁 Local Storage Structure

```
local_storage/
├── documents/
│   ├── patient_1/
│   │   ├── blood_report_2025_11_15.pdf
│   │   └── blood_report_2025_10_20.pdf
│   ├── patient_2/
│   │   └── lab_results.pdf
│   └── ...
└── temp/
    └── processing/
```

---

## 🔄 Data Flow

### Upload Process:
```
1. User uploads PDF
   ↓
2. PDF saved to local_storage/
   ↓
3. OCR extracts text
   ↓
4. Gemini AI extracts structured data
   ↓
5. Markdown content generated
   ↓
6. Data + Markdown → Supabase
   ↓
7. PDF stays in local_storage/
```

### Retrieval Process:
```
1. User requests patient data
   ↓
2. Fetch from Supabase (fast)
   ↓
3. Display markdown content
   ↓
4. If original PDF needed:
   - Check local_storage/
   - Serve from local file
```

---

## 📊 Example: Complete Patient Record in Supabase

```json
{
  "patient": {
    "patient_id": 1,
    "name": "John Doe",
    "age": 45,
    "gender": "Male"
  },
  "blood_tests": [
    {
      "test_id": 1,
      "test_date": "2025-11-15",
      "hemoglobin": 14.5,
      "glucose": 95
    },
    {
      "test_id": 2,
      "test_date": "2025-10-15",
      "hemoglobin": 14.2,
      "glucose": 98
    }
  ],
  "test_parameters": [
    {
      "test_id": 1,
      "parameter_name": "Hemoglobin",
      "value": 14.5,
      "unit": "g/dL"
    },
    {
      "test_id": 1,
      "parameter_name": "WBC Count",
      "value": 7500,
      "unit": "cells/μL"
    }
  ],
  "documents": [
    {
      "doc_id": 1,
      "file_name": "blood_report_2025_11_15.pdf",
      "markdown_content": "# Blood Test Report\n\n..."
    }
  ],
  "studies": [
    {
      "study_id": 1,
      "study_name": "Diabetes Study",
      "group_name": "Control Group"
    }
  ]
}
```

---

## 🔍 Querying Data

### Get Patient with All Tests:
```python
from src.supabase_database import get_supabase_db

db = get_supabase_db()

# Get patient
patient = db.get_patient(1)

# Get all tests
tests = db.get_patient_tests(1)

# Get all parameters
params = db.get_patient_parameters(1)
```

### Get Study with Patients:
```python
# Get study
study = db.get_study(1)

# Get all patients in study
patients = db.get_study_patients(1)

# Get available parameters
parameters = db.get_available_parameters(1)
```

---

## 💾 Storage Estimates

### Per Patient:
- Patient info: ~200 bytes
- Blood test: ~500 bytes
- Test parameters (50): ~5 KB
- Document markdown: ~10-50 KB
- **Total per patient: ~15-55 KB**

### Per Study:
- Study info: ~500 bytes
- Groups (3): ~300 bytes
- Patient relationships (100): ~5 KB
- Analytics cache: ~50-200 KB
- **Total per study: ~55-205 KB**

### For 1000 Patients:
- Patient data: ~15-55 MB
- Studies (10): ~0.5-2 MB
- **Total: ~15-57 MB**

**Supabase Free Tier:** 500 MB database storage
**Estimated capacity:** ~5,000-10,000 patients

---

## 🎯 Benefits of This Approach

1. **Fast Queries**: All structured data in PostgreSQL
2. **Searchable**: Full-text search on markdown content
3. **Scalable**: Can handle thousands of patients
4. **Cost-Effective**: Only store essential data
5. **Portable**: Markdown is universal format
6. **Privacy**: PDFs stay on your server
7. **Backup**: Easy to export/import JSON data

---

## 🔐 Security

- All data encrypted at rest (Supabase default)
- Row Level Security (RLS) enabled
- Service role key kept secret
- No PHI in public fields
- Audit logs available

---

**📝 Note:** This format ensures efficient storage while maintaining all necessary clinical data for analysis and research!
