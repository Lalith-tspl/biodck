# Medical Document Processing API Documentation

## Overview

This FastAPI service provides comprehensive medical document processing capabilities, including:
- **OCR & Document Conversion**: Convert PDFs/images to structured Markdown
- **AI-Powered Extraction**: Extract patient demographics and blood test parameters using Google Gemini AI
- **Data Management**: Store and retrieve patient records, test results, and parameters
- **Analytics & Visualization**: Generate charts and population-level analytics
- **Export Capabilities**: Export data to Excel, CSV, and Markdown formats

## Base URLs

- **Local Development**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **API Prefix**: All medical endpoints are prefixed with `/api`

## Quick Start

### Starting the Server

**Windows (PowerShell):**
```powershell
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

**Linux/Mac:**
```bash
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

### Environment Setup

**Required Environment Variables:**
- `GEMINI_API_KEY`: Your Google Gemini API key for AI extraction

**Optional Configuration:**
- Database path defaults to `medical_web_data.db` in the working directory
- CORS is enabled for all origins in development mode

### Authentication

- **Current**: No authentication required (development mode)
- **Production**: Implement API gateway with JWT/OAuth2 authentication
- **CORS**: Open to all origins in development; restrict in production

## Content Types & Formats

### Request Formats
- `multipart/form-data` - File uploads
- `application/json` - JSON payloads
- Query parameters for filtering and options

### Response Formats
- `application/json` - Standard API responses
- `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` - Excel exports
- `text/markdown` - Markdown document exports
- `text/csv` - CSV exports

## Supported Document Formats

### Medical Documents
- **PDF**: Lab reports, test results, prescriptions
- **Images**: `.jpg`, `.jpeg`, `.png`, `.tiff`, `.bmp`, `.webp`
- **Office Documents**: `.doc`, `.docx` (requires LibreOffice)
- **Text Files**: `.txt`, `.csv`

### Processing Capabilities
- **OCR**: Optical Character Recognition for scanned documents
- **Table Extraction**: Preserves table structure from lab reports
- **AI Extraction**: Automatically extracts:
  - Patient demographics (name, age, gender, contact)
  - Blood test parameters with values, units, and reference ranges
  - Test dates and metadata
  - Clinical observations and notes

## Typical Workflows

### Workflow 1: Document Upload & Processing (OCR)
```
1. POST /upload/ → Upload document(s)
2. GET /progress/{file_id} → Poll until complete
3. GET /download-markdown/{markdown_id} → Download processed text
4. DELETE /cleanup/{file_id} → Clean up (optional)
```

### Workflow 2: Medical Document Processing (AI Extraction)
```
1. POST /api/process-document → Upload medical document
2. Response contains extracted patient data and parameters
3. GET /api/patients/{patient_id}/parameters → Retrieve all parameters
4. GET /api/patients/{patient_id}/chart-data → Get visualization data
```

### Workflow 3: Batch Processing
```
1. POST /api/process-documents-batch → Upload multiple documents
2. Response contains results for each document
3. GET /api/patients → List all patients
4. GET /api/export/excel → Export all data
```

## Architecture Notes

- **Storage**: SQLite database (`medical_web_data.db`) for persistent data
- **In-Memory Cache**: Temporary storage for OCR progress tracking
- **AI Processing**: Uses Google Gemini 1.5 Flash for parameter extraction
- **Concurrency**: Thread pool for parallel page processing
- **Windows Optimization**: Uses PyMuPDF for fast text extraction to avoid file locking

---

## Endpoints

### POST /upload/

- Description: Upload one or more files and process them in parallel. Returns per-file results and a `markdown_id` if markdown was generated.
- Query params:
  - force_ocr: boolean (default: true)
- Body (multipart/form-data):
  - files: repeated file field (use `files=@path` multiple times)
- Response 200 (application/json):
  - total_processing_time_seconds: number
  - results: array of objects
    - file_name: string
    - page_count: integer
    - processing_time_seconds: number
    - status: string ("Success" or "Error: ...")
    - content_preview: string (first 100 chars or fallback)
    - markdown_content: string|null
    - ocr_pdf_id: null (reserved for future use)
    - markdown_id: string|null (use with GET /download-markdown/{md_id})
    - file_id: string (use with GET /progress/{file_id})

Example cURL (multiple files):

```
curl -X POST "http://localhost:8000/upload/?force_ocr=true" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@C:/path/report1.pdf" \
  -F "files=@C:/path/report2.png"
```

Example response (truncated):

```
{
  "total_processing_time_seconds": 12.37,
  "results": [
    {
      "file_name": "report1.pdf",
      "page_count": 3,
      "processing_time_seconds": 6.14,
      "status": "Success",
      "content_preview": "# Page 1...",
      "markdown_content": "# Page 1...\n---\n",
      "ocr_pdf_id": null,
      "markdown_id": "1a2b3c...",
      "file_id": "a5c3e..."
    }
  ]
}
```

Client-side Python example:

```python
import requests

url = "http://localhost:8000/upload/"
params = {"force_ocr": True}
files = [
    ("files", ("report1.pdf", open("report1.pdf", "rb"), "application/pdf")),
    ("files", ("image1.png", open("image1.png", "rb"), "image/png")),
]
resp = requests.post(url, params=params, files=files, timeout=300)
resp.raise_for_status()

for item in resp.json()["results"]:
    file_id = item["file_id"]
    md_id = item.get("markdown_id")
    # poll progress, then download markdown
```

Errors:
- 400: No files uploaded
- 500: Unexpected internal error (response will include per-file error messages when possible)

Behavior notes:
- Each file is split into pages and processed with a small thread pool
- Enhanced markdown cleaning preserves tables when possible

---

### GET /progress/{file_id}

- Description: Poll for per-file progress
- Path params:
  - file_id: string (from POST /upload/ result)
- Response 200 (application/json):
  - file_id: string
  - page_count: integer
  - pages_processed: integer
  - failed_pages: array of strings (messages)

Example:

```
curl http://localhost:8000/progress/a5c3e...
```

Response:

```
{
  "file_id": "a5c3e...",
  "page_count": 3,
  "pages_processed": 3,
  "failed_pages": []
}
```

---

### GET /download-markdown/{md_id}

- Description: Download generated Markdown by its id
- Path params:
  - md_id: string (from POST /upload/ result)
- Response 200 (text/markdown): streaming file with Content-Disposition
- Errors:
  - 404: Markdown file not found

Example:

```
curl -L -o converted_document.md http://localhost:8000/download-markdown/1a2b3c...
```

---

### DELETE /cleanup/{file_id}

- Description: Remove in-memory data for a file and its recent results
- Path params:
  - file_id: string
- Response 200 (application/json):
  - message: string

Example:

```
curl -X DELETE http://localhost:8000/cleanup/a5c3e...
```

Note: In-memory storage is ephemeral. For long-running services, persist outputs in your app and call cleanup.

---

### GET /health

- Description: Liveness check
- Response 200 (application/json):
  - status: "healthy"
  - timestamp: number

Example:

```
curl http://localhost:8000/health
```

---

## Using from another app

- Upload -> Poll -> Download -> Cleanup workflow (see above)
- CORS is open; from browser apps you can call directly with multipart/form-data
- Recommend persisting downloaded markdown to your own storage (DB/blob) and linking back to your entities

### Postman tips

- Set method: POST, URL: /upload/?force_ocr=true
- Body: form-data, key: files (type: File), add multiple rows for each file
- Save `file_id` and `markdown_id` from response for follow-up calls

---

## Local API (for Python integration)

- Function `process_file_sync(file_path: str, force_ocr: bool = True) -> Dict[str, Any]` in `src/fastapi_ocr_processor.py`
  - Directly process a local file without HTTP
  - Returns: { success, text, num_pages, tables, sections, processing_time }

Example:

```python
from src.fastapi_ocr_processor import process_file_sync
result = process_file_sync("report.pdf", force_ocr=True)
print(result["text"][:500])
```

---

## Limitations & Notes

- force_ocr may be limited on Windows; service uses text extraction to avoid file-locking issues
- Markdown and progress kept in-memory; not durable across restarts
- LibreOffice conversion is optional; if missing, DOC/DOCX fall back to text extraction

## Status Codes

- **200**: Success
- **400**: Bad Request (missing parameters, invalid input)
- **404**: Not Found (resource doesn't exist)
- **500**: Internal Server Error (processing failure, AI errors)

---

# Medical API Endpoints (`/api` prefix)

All endpoints below are prefixed with `/api`. For example: `http://localhost:8000/api/stats`

---

## System & Statistics

### GET /api/stats

Get system-wide statistics and metrics.

**Response 200** (application/json):
```json
{
  "totalPatients": 15,
  "totalTests": 42,
  "avgAge": 45.3,
  "processed": 98,
  "uniqueParameters": 38
}
```

**Example**:
```bash
curl http://localhost:8000/api/stats
```

**Use Cases**:
- Dashboard overview
- System health monitoring
- Quick metrics display

---

### GET /api/parameters/available

Get list of all unique parameters extracted across all tests.

**Response 200** (application/json):
```json
[
  {
    "name": "hemoglobin",
    "display_name": "Hemoglobin",
    "unit": "g/dL",
    "category": "Complete Blood Count"
  },
  {
    "name": "glucose_fasting",
    "display_name": "Glucose (Fasting)",
    "unit": "mg/dL",
    "category": "Blood Sugar"
  }
]
```

**Example**:
```bash
curl http://localhost:8000/api/parameters/available
```

**Use Cases**:
- Populate parameter selection dropdowns
- Build dynamic chart configurations
- Parameter standardization reference

---

### GET /api/health

Health check endpoint for monitoring.

**Response 200** (application/json):
```json
{
  "status": "healthy",
  "service": "medical-api",
  "timestamp": "2024-11-14T14:30:00.123456"
}
```

**Example**:
```bash
curl http://localhost:8000/api/health
```

---

## Patient Management

### GET /api/patients

Get list of all patients with summary information.

**Response 200** (application/json):
```json
[
  {
    "id": "P001",
    "name": "John Doe",
    "age": 45,
    "gender": "Male",
    "tests": 3,
    "lastTest": "2024-11-14",
    "parameters": 38
  },
  {
    "id": "P002",
    "name": "Jane Smith",
    "age": 32,
    "gender": "Female",
    "tests": 2,
    "lastTest": "2024-11-10",
    "parameters": 42
  }
]
```

**Example**:
```bash
curl http://localhost:8000/api/patients
```

**Python Example**:
```python
import requests

response = requests.get("http://localhost:8000/api/patients")
patients = response.json()

for patient in patients:
    print(f"{patient['name']} - {patient['tests']} tests, {patient['parameters']} parameters")
```

---

### GET /api/patients/{patient_id}

Get detailed information for a specific patient including all tests and parameters.

**Path Parameters**:
- `patient_id` (integer): Patient ID (e.g., 1, 2, 3)

**Response 200** (application/json):
```json
{
  "patient_id": 1,
  "name": "John Doe",
  "age": 45,
  "gender": "Male",
  "contact": "+1-555-0123",
  "created_at": "2024-11-01 10:30:00",
  "tests": [
    {
      "test_id": 1,
      "patient_id": 1,
      "test_date": "2024-11-14",
      "test_type": "Complete Blood Count"
    }
  ],
  "parameters": [
    {
      "test_id": 1,
      "parameter_name": "Hemoglobin",
      "normalized_name": "hemoglobin",
      "value": 14.5,
      "unit": "g/dL",
      "ref_min": 13.5,
      "ref_max": 17.5
    }
  ]
}
```

**Response 404**:
```json
{
  "detail": "Patient not found"
}
```

**Example**:
```bash
curl http://localhost:8000/api/patients/1
```

---

### GET /api/patients/{patient_id}/tests

Get all blood tests for a specific patient.

**Path Parameters**:
- `patient_id` (integer): Patient ID

**Response 200** (application/json):
```json
[
  {
    "test_id": 1,
    "patient_id": 1,
    "test_date": "2024-11-14",
    "test_type": "Complete Blood Count",
    "lab_name": "City Lab",
    "doctor_name": "Dr. Smith"
  },
  {
    "test_id": 2,
    "patient_id": 1,
    "test_date": "2024-10-15",
    "test_type": "Lipid Profile",
    "lab_name": "City Lab",
    "doctor_name": "Dr. Smith"
  }
]
```

**Example**:
```bash
curl http://localhost:8000/api/patients/1/tests
```

---

### GET /api/patients/{patient_id}/parameters

Get all test parameters for a patient in long format (one row per parameter per test).

**Path Parameters**:
- `patient_id` (integer): Patient ID

**Response 200** (application/json):
```json
[
  {
    "test_id": 1,
    "patient_id": 1,
    "test_date": "2024-11-14",
    "parameter_name": "Hemoglobin",
    "normalized_name": "hemoglobin",
    "value": 14.5,
    "value_text": null,
    "unit": "g/dL",
    "ref_min": 13.5,
    "ref_max": 17.5,
    "category": "Complete Blood Count"
  },
  {
    "test_id": 1,
    "patient_id": 1,
    "test_date": "2024-11-14",
    "parameter_name": "WBC Count",
    "normalized_name": "wbc",
    "value": 7500,
    "value_text": null,
    "unit": "cells/μL",
    "ref_min": 4000,
    "ref_max": 11000,
    "category": "Complete Blood Count"
  }
]
```

**Notes**:
- Returns empty array `[]` if no parameters found
- Values are sanitized (NaN/Inf replaced with null)
- Includes reference ranges when available

**Example**:
```bash
curl http://localhost:8000/api/patients/1/parameters
```

---

### GET /api/patients/{patient_id}/chart-data

Get formatted data optimized for time-series charts and visualizations.

**Path Parameters**:
- `patient_id` (integer): Patient ID

**Response 200** (application/json):
```json
{
  "data": [
    {
      "date": "2024-10-15",
      "hemoglobin": 13.8,
      "glucose_fasting": 95,
      "cholesterol_total": 180,
      "wbc": 7200
    },
    {
      "date": "2024-11-14",
      "hemoglobin": 14.5,
      "glucose_fasting": 92,
      "cholesterol_total": 175,
      "wbc": 7500
    }
  ],
  "parameters": [
    "hemoglobin",
    "glucose_fasting",
    "cholesterol_total",
    "wbc"
  ]
}
```

**Data Format**:
- Wide format: Each row is a test date with parameters as columns
- Dates are strings in ISO format
- Missing values are `null`
- Parameters array lists all available parameters for this patient

**Example**:
```bash
curl http://localhost:8000/api/patients/1/chart-data
```

**JavaScript Example**:
```javascript
fetch('http://localhost:8000/api/patients/1/chart-data')
  .then(res => res.json())
  .then(data => {
    // data.data = array of time points
    // data.parameters = available parameters
    console.log(`Found ${data.data.length} test dates`);
    console.log(`Parameters: ${data.parameters.join(', ')}`);
  });
```

---

## Document Processing

### POST /api/process-document

Upload and process a single medical document with AI extraction.

**Request**:
- Content-Type: `multipart/form-data`
- Body: `file` (binary file upload)

**Supported Files**:
- PDF lab reports
- Image scans (JPG, PNG, TIFF)
- Office documents (DOC, DOCX)

**Response 200** (application/json):
```json
{
  "success": true,
  "patient_id": 1,
  "patient_name": "John Doe",
  "patient_age": 45,
  "patient_gender": "Male",
  "test_id": 1,
  "test_date": "2024-11-14",
  "extracted_parameters": [
    {
      "parameter_name": "Hemoglobin",
      "normalized_name": "hemoglobin",
      "value": 14.5,
      "unit": "g/dL",
      "ref_min": 13.5,
      "ref_max": 17.5
    }
  ],
  "parameter_count": 38
}
```

**Response 500**:
```json
{
  "detail": "Failed to process document"
}
```

**cURL Example**:
```bash
curl -X POST "http://localhost:8000/api/process-document" \
  -H "accept: application/json" \
  -F "file=@/path/to/lab_report.pdf"
```

**Python Example**:
```python
import requests

url = "http://localhost:8000/api/process-document"
files = {"file": open("lab_report.pdf", "rb")}

response = requests.post(url, files=files)
result = response.json()

print(f"Extracted {result['parameter_count']} parameters")
print(f"Patient: {result['patient_name']}, Age: {result['patient_age']}")
```

**Processing Steps**:
1. OCR/text extraction from document
2. AI analysis using Google Gemini
3. Extract patient demographics
4. Extract test parameters with values and ranges
5. Store in database
6. Return structured results

---

### POST /api/process-documents-batch

Process multiple medical documents in a single request.

**Request**:
- Content-Type: `multipart/form-data`
- Body: Multiple `files` fields

**Response 200** (application/json):
```json
{
  "results": [
    {
      "filename": "report1.pdf",
      "success": true,
      "patient_id": 1,
      "parameter_count": 38
    },
    {
      "filename": "report2.pdf",
      "success": true,
      "patient_id": 2,
      "parameter_count": 42
    },
    {
      "filename": "report3.pdf",
      "success": false,
      "error": "Failed to extract text"
    }
  ],
  "total": 3,
  "successful": 2
}
```

**cURL Example**:
```bash
curl -X POST "http://localhost:8000/api/process-documents-batch" \
  -F "files=@report1.pdf" \
  -F "files=@report2.pdf" \
  -F "files=@report3.pdf"
```

**Python Example**:
```python
import requests

url = "http://localhost:8000/api/process-documents-batch"
files = [
    ("files", open("report1.pdf", "rb")),
    ("files", open("report2.pdf", "rb")),
    ("files", open("report3.pdf", "rb"))
]

response = requests.post(url, files=files)
result = response.json()

print(f"Processed {result['successful']}/{result['total']} documents")
for r in result['results']:
    if r['success']:
        print(f"✓ {r['filename']}: {r['parameter_count']} parameters")
    else:
        print(f"✗ {r['filename']}: {r['error']}")
```

---

## Data Export

### GET /api/export/excel

Export all system data to Excel format with multiple sheets.

**Response 200**:
- Content-Type: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- File download with timestamp in filename

**Excel Sheets**:
1. **Patients**: All patient demographics
2. **Blood Tests**: All test records
3. **Parameters_Long**: All parameters in long format (one row per parameter)
4. **Parameters_Wide**: Pivoted format (parameters as columns)

**Example**:
```bash
curl -o medical_export.xlsx http://localhost:8000/api/export/excel
```

**JavaScript Download**:
```javascript
window.location.href = 'http://localhost:8000/api/export/excel';
```

---

### GET /api/export/patient/{patient_id}/excel

Export single patient's data to Excel.

**Path Parameters**:
- `patient_id` (integer): Patient ID

**Response 200**:
- Excel file with sheets: Patient Info, Tests, Parameters

**Response 404**:
```json
{
  "detail": "Patient not found"
}
```

**Example**:
```bash
curl -o patient_1.xlsx http://localhost:8000/api/export/patient/1/excel
```

---

### GET /api/export/patient/{patient_id}/markdown

Export patient's latest processed document as Markdown.

**Path Parameters**:
- `patient_id` (integer): Patient ID

**Response 200**:
- Content-Type: `text/markdown`
- Markdown file download

**Response 404**:
```json
{
  "detail": "No markdown found for this patient"
}
```

**Example**:
```bash
curl -o report.md http://localhost:8000/api/export/patient/1/markdown
```

---

## Analytics

### GET /api/analytics/population

Get population-level analytics and distributions.

**Response 200** (application/json):
```json
{
  "age_distribution": [
    {"group": "21-30", "count": 5},
    {"group": "31-40", "count": 8},
    {"group": "41-50", "count": 12},
    {"group": "51-60", "count": 7},
    {"group": "60+", "count": 3}
  ],
  "gender_distribution": [
    {"gender": "Male", "count": 20},
    {"gender": "Female", "count": 15}
  ],
  "total_patients": 35,
  "total_tests": 98
}
```

**Example**:
```bash
curl http://localhost:8000/api/analytics/population
```

**Use Cases**:
- Population health dashboards
- Demographic analysis
- Research statistics

---

## Error Handling

### Standard Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Scenarios

**400 Bad Request**:
- Missing required file upload
- Invalid patient ID format
- Malformed request body

**404 Not Found**:
- Patient doesn't exist
- No data available for requested resource
- Markdown file not found

**500 Internal Server Error**:
- AI extraction failure
- Database connection issues
- File processing errors
- Out of range float values (now handled with sanitization)

### Error Handling Best Practices

```python
import requests

try:
    response = requests.get("http://localhost:8000/api/patients/999")
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 404:
        print("Patient not found")
    elif e.response.status_code == 500:
        print(f"Server error: {e.response.json()['detail']}")
except requests.exceptions.RequestException as e:
    print(f"Connection error: {e}")
```

---

## Rate Limiting & Performance

### Current Limitations
- No rate limiting implemented (add in production)
- Concurrent document processing limited by thread pool
- AI extraction rate limited by Gemini API quotas

### Performance Tips
- Use batch endpoints for multiple documents
- Cache patient lists on frontend
- Poll chart data only when needed
- Use export endpoints for bulk data retrieval

---

## Integration Examples

### React Frontend Integration

```javascript
// API service module
const API_BASE = 'http://localhost:8000/api';

export const api = {
  // Get all patients
  getPatients: async () => {
    const res = await fetch(`${API_BASE}/patients`);
    return res.json();
  },
  
  // Upload document
  uploadDocument: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const res = await fetch(`${API_BASE}/process-document`, {
      method: 'POST',
      body: formData
    });
    return res.json();
  },
  
  // Get chart data
  getChartData: async (patientId) => {
    const res = await fetch(`${API_BASE}/patients/${patientId}/chart-data`);
    return res.json();
  }
};
```

### Python Backend Integration

```python
import requests

class MedicalAPIClient:
    def __init__(self, base_url="http://localhost:8000/api"):
        self.base_url = base_url
    
    def get_patients(self):
        response = requests.get(f"{self.base_url}/patients")
        response.raise_for_status()
        return response.json()
    
    def process_document(self, file_path):
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.base_url}/process-document",
                files=files
            )
        response.raise_for_status()
        return response.json()
    
    def export_excel(self, output_path):
        response = requests.get(f"{self.base_url}/export/excel")
        response.raise_for_status()
        with open(output_path, 'wb') as f:
            f.write(response.content)

# Usage
client = MedicalAPIClient()
patients = client.get_patients()
result = client.process_document("lab_report.pdf")
client.export_excel("export.xlsx")
```

---

## Testing with Postman

### Collection Setup

1. **Create Environment**:
   - Variable: `base_url` = `http://localhost:8000`
   - Variable: `api_prefix` = `/api`

2. **Common Requests**:

**Get Stats**:
- Method: GET
- URL: `{{base_url}}{{api_prefix}}/stats`

**Upload Document**:
- Method: POST
- URL: `{{base_url}}{{api_prefix}}/process-document`
- Body: form-data
- Key: `file` (type: File)

**Get Patient Data**:
- Method: GET
- URL: `{{base_url}}{{api_prefix}}/patients/1`

---

## Troubleshooting

### Common Issues

**Issue**: "Out of range float values are not JSON compliant"
- **Fixed**: All endpoints now sanitize NaN/Inf values
- **Solution**: Update to latest version

**Issue**: "Patient not found" (404)
- **Cause**: Invalid patient_id or patient doesn't exist
- **Solution**: Check patient ID, use GET /api/patients to list all

**Issue**: Document processing fails
- **Cause**: Invalid file format, AI extraction error, missing API key
- **Solution**: Check GEMINI_API_KEY environment variable, verify file format

**Issue**: Empty parameters returned
- **Cause**: No tests processed for patient, or extraction failed
- **Solution**: Process documents first, check test_parameters table

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Database Inspection

```python
import sqlite3

conn = sqlite3.connect('medical_web_data.db')
cursor = conn.cursor()

# Check patients
cursor.execute("SELECT * FROM patients")
print(cursor.fetchall())

# Check parameters
cursor.execute("SELECT COUNT(*) FROM test_parameters")
print(f"Total parameters: {cursor.fetchone()[0]}")
```

---

## Production Deployment Checklist

- [ ] Set `GEMINI_API_KEY` environment variable
- [ ] Configure CORS for specific origins only
- [ ] Implement authentication (JWT/OAuth2)
- [ ] Add rate limiting
- [ ] Set up HTTPS/TLS
- [ ] Configure database backups
- [ ] Set up monitoring and logging
- [ ] Add request validation middleware
- [ ] Implement API versioning
- [ ] Set up load balancing for scaling

---

## API Changelog

### Version 1.1 (Current)
- ✅ Fixed JSON serialization error for NaN/Inf values
- ✅ Added `sanitize_dataframe_for_json()` helper
- ✅ Improved chart data endpoint reliability

### Version 1.0
- Initial release with OCR and AI extraction
- Patient management endpoints
- Export capabilities
- Analytics endpoints
