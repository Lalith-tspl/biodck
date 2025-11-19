# Medical Dashboard Frontend

React-based frontend for the Medical Document Processing System.

## Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start the development server:
```bash
npm start
```

The app will run on http://localhost:3000 and proxy API requests to http://localhost:8000

## Backend Connection

Make sure the FastAPI backend is running:
```bash
cd ..
uvicorn src.fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

## Features

- Upload medical documents (PDF/Images)
- AI-powered parameter extraction
- Dynamic visualization based on extracted data
- Patient management
- Export to Excel/Markdown
- Real-time processing status

## API Endpoints Used

- POST /api/process-document - Upload and process documents
- GET /api/patients - List all patients
- GET /api/patients/{id}/chart-data - Get chart data for patient
- GET /api/stats - System statistics
- GET /api/parameters/available - Available parameters
- GET /api/export/excel - Export all data
