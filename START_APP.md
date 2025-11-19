# 🚀 Quick Start Guide

## ✅ Setup Complete!

All mock data has been removed. The app now connects to your real FastAPI backend.

## Start the Application

### Step 1: Start Backend (Terminal 1)

```bash
# From project root
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

**Or use the batch file:**
```bash
start_backend.bat
```

✅ Backend running at: **http://localhost:8000**
📚 API Docs: **http://localhost:8000/docs**

### Step 2: Start Frontend (Terminal 2)

```bash
cd frontend
npm install
npm start
```

**Or use the batch file:**
```bash
cd frontend
start_frontend.bat
```

✅ Frontend running at: **http://localhost:3000**

## 🎯 What's Connected:

### ✅ Real Data (No Mock):
- **Patients** - Loaded from database via `/api/patients`
- **Stats** - Real counts via `/api/stats`
- **Parameters** - Dynamically extracted via `/api/parameters/available`
- **File Upload** - Processes real documents via `/api/process-document`
- **Charts** - Display actual extracted data via `/api/patients/{id}/chart-data`

### ✅ Features Working:
1. **Upload Tab** - Upload PDF/images, real AI extraction
2. **Patients Tab** - View all patients from database
3. **Visualization Tab** - Charts based on extracted parameters
4. **Trends Tab** - Real parameter trends over time
5. **Comparison Tab** - Compare latest test results
6. **Export Tab** - Download Excel/CSV with real data

## 🧪 Test It:

1. Open http://localhost:3000
2. Go to "Upload & Process" tab
3. Upload a medical document (PDF or image)
4. Watch real-time processing
5. See extracted parameters appear
6. View patients and charts with actual data

## 📊 API Endpoints Being Used:

- `GET /api/stats` - System statistics
- `GET /api/patients` - All patients
- `GET /api/patients/{id}/chart-data` - Chart data
- `POST /api/process-document` - Upload & process
- `GET /api/parameters/available` - Available parameters
- `GET /api/export/excel` - Export data

## 🔧 Troubleshooting:

### Backend not starting?
```bash
pip install -r requirements.txt
```

### Frontend not starting?
```bash
cd frontend
npm install
```

### CORS errors?
Backend already has CORS enabled for localhost:3000

### No data showing?
Upload at least one document first to populate the database

## 📝 Changes Made:

✅ Removed all mock data arrays
✅ Added API import
✅ Connected file upload to real backend
✅ Load patients from database on mount
✅ Load stats from backend
✅ Load available parameters dynamically
✅ Charts display real extracted data
✅ Patient selection loads real chart data

## 🎉 You're Ready!

The app is now fully connected to your backend with **NO MOCK DATA**.
All data comes from real document processing and database queries.
