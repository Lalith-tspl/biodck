# ✅ Supabase Integration Complete!

## 🎉 Your Project is Now Connected to Supabase!

The entire application has been integrated with Supabase. You can now switch between SQLite (local) and Supabase (cloud) with a single environment variable.

---

## 📁 New Files Created

### 1. **Configuration Files**
- `src/config.py` - Central configuration management
- `src/database_factory.py` - Database abstraction layer
- `.env.example` - Updated with `USE_SUPABASE` flag

### 2. **Updated Files**
- `src/api_routes.py` - Now uses database factory
- `src/study_api_routes.py` - Now uses database factory  
- `src/medical_document_processor.py` - Added Supabase support

---

## 🚀 How to Use

### Step 1: Configure Your .env File

Make sure your `.env` file has these settings:

```env
# ═══════════════════════════════════════════════════════════════
# DATABASE CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Use Supabase (true) or SQLite (false)
USE_SUPABASE=true

# ═══════════════════════════════════════════════════════════════
# SUPABASE CONFIGURATION
# ═══════════════════════════════════════════════════════════════

SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key-here
SUPABASE_ANON_KEY=your-anon-key-here

# ═══════════════════════════════════════════════════════════════
# GEMINI AI CONFIGURATION
# ═══════════════════════════════════════════════════════════════

GEMINI_API_KEY=AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M

# ═══════════════════════════════════════════════════════════════
# APPLICATION SETTINGS
# ═══════════════════════════════════════════════════════════════

ENVIRONMENT=production
DEBUG=false
LOCAL_STORAGE_PATH=./local_storage
```

### Step 2: Install Dependencies

```bash
pip install supabase python-dotenv
```

Or install all:
```bash
pip install -r requirements.txt
```

### Step 3: Start the Application

```bash
# Start backend
python -m uvicorn src.fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000

# Start frontend (in another terminal)
cd frontend
npm start
```

---

## 🔄 Switching Between Databases

### Use Supabase (Cloud):
```env
USE_SUPABASE=true
```

### Use SQLite (Local):
```env
USE_SUPABASE=false
```

**That's it!** The application will automatically use the correct database.

---

## 📊 What Happens Now

### When `USE_SUPABASE=true`:

1. **All API calls** go to Supabase PostgreSQL
2. **Patient data** stored in Supabase
3. **Blood tests** stored in Supabase
4. **Test parameters** stored in Supabase
5. **Markdown content** stored in Supabase
6. **Studies & groups** stored in Supabase
7. **PDFs** still stored locally in `./local_storage/`

### When `USE_SUPABASE=false`:

1. Everything uses SQLite (`medical_web_data.db`)
2. Works completely offline
3. Good for development/testing

---

## 🧪 Testing the Integration

### Test 1: Check Configuration

```bash
python -c "from src.config import *; print(f'Using Supabase: {USE_SUPABASE}')"
```

Expected output:
```
🔧 Configuration loaded:
   Environment: production
   Database: Supabase
   Local Storage: ./local_storage
Using Supabase: True
```

### Test 2: Test Database Connection

```bash
python -c "from src.database_factory import get_database; db = get_database(); print('✅ Database connected!')"
```

Expected output:
```
📊 Using Supabase database
✅ Supabase connection established!
✅ Database connected!
```

### Test 3: Create a Test Patient

```python
from src.database_factory import get_database

db = get_database()

# Create patient
patient_id = db.create_patient(
    name="Test Patient",
    age=30,
    gender="Male",
    contact="test@example.com"
)

print(f"✅ Patient created with ID: {patient_id}")

# Retrieve patient
patient = db.get_patient(patient_id)
print(f"✅ Patient retrieved: {patient}")
```

### Test 4: Upload a Document

1. Start the backend server
2. Go to `http://localhost:3000`
3. Upload a medical document
4. Check Supabase dashboard → Table Editor → `documents` table
5. You should see the markdown content stored!

---

## 📋 API Endpoints (All Work with Supabase)

### Patient Management
- `GET /api/patients` - Get all patients
- `GET /api/patients/{id}` - Get patient by ID
- `POST /api/process-document` - Upload and process document

### Study Management
- `GET /api/studies` - Get all studies
- `POST /api/studies` - Create new study
- `GET /api/studies/{id}/patients` - Get study patients
- `POST /api/studies/{id}/analytics/correlation` - Run correlation analysis
- `POST /api/studies/{id}/analytics/advanced-viz` - Generate visualizations

**All endpoints now automatically use Supabase!**

---

## 🔍 Verifying Data in Supabase

### Method 1: Supabase Dashboard

1. Go to your Supabase project
2. Click **Table Editor**
3. Select any table (e.g., `patients`)
4. View all data

### Method 2: SQL Editor

```sql
-- Count patients
SELECT COUNT(*) FROM patients;

-- View recent patients
SELECT * FROM patients ORDER BY created_at DESC LIMIT 10;

-- View documents with markdown
SELECT 
    file_name,
    LENGTH(markdown_content) as content_size,
    uploaded_at
FROM documents
ORDER BY uploaded_at DESC;

-- View study summary
SELECT 
    s.study_name,
    COUNT(DISTINCT sp.patient_id) as patient_count
FROM studies s
LEFT JOIN study_patients sp ON s.study_id = sp.study_id
GROUP BY s.study_id;
```

---

## 🎯 Key Features

### ✅ Automatic Database Selection
- Set `USE_SUPABASE=true` or `false`
- No code changes needed
- Switch anytime

### ✅ Backward Compatible
- Existing SQLite code still works
- Can run both databases side-by-side
- Easy migration path

### ✅ Markdown Storage
- PDFs stay local (not uploaded to Supabase)
- Only markdown content stored in cloud
- Saves storage costs

### ✅ Full Feature Support
- All analytics work with Supabase
- All visualizations work
- All study management works
- All patient management works

---

## 🔄 Migration Workflow

If you have existing SQLite data:

### Step 1: Backup SQLite Database
```bash
copy medical_web_data.db medical_web_data.db.backup
```

### Step 2: Run Migration Script
```bash
python migrate_to_supabase.py
```

### Step 3: Verify Migration
Check Supabase dashboard to confirm all data is there.

### Step 4: Switch to Supabase
```env
USE_SUPABASE=true
```

### Step 5: Test Application
Test all features to ensure everything works.

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                        │
│                  http://localhost:3000                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP/REST API
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  FastAPI Backend                            │
│                  http://localhost:8000                      │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Database Factory                           │  │
│  │  (Checks USE_SUPABASE environment variable)         │  │
│  └──────────────┬───────────────────────┬───────────────┘  │
│                 │                       │                   │
│     ┌───────────▼──────────┐  ┌────────▼────────────┐     │
│     │  Supabase Database   │  │  SQLite Database    │     │
│     │  (USE_SUPABASE=true) │  │  (USE_SUPABASE=false)│    │
│     └──────────────────────┘  └─────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
                         │
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  Local File Storage                         │
│              ./local_storage/documents/                     │
│            (PDFs and original files)                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛡️ Security Best Practices

1. **Never commit .env file** to git
2. **Use service_role key** only in backend
3. **Use anon key** in frontend (if needed)
4. **Enable RLS** in Supabase (already done in schema)
5. **Rotate keys** periodically
6. **Monitor usage** in Supabase dashboard

---

## 📈 Performance Tips

1. **Indexes**: Already created in schema for common queries
2. **Batch operations**: Use `insert()` with arrays for multiple rows
3. **Select only needed columns**: Use `.select("col1, col2")` instead of `.select("*")`
4. **Cache results**: Store analytics results in `study_analytics` table
5. **Connection pooling**: Supabase handles this automatically

---

## 🐛 Troubleshooting

### Issue: "Missing Supabase credentials"
**Solution:** Check your `.env` file has `SUPABASE_URL` and `SUPABASE_SERVICE_KEY`

### Issue: "Table does not exist"
**Solution:** Run `supabase_schema.sql` in Supabase SQL Editor

### Issue: Still using SQLite
**Solution:** Make sure `USE_SUPABASE=true` in `.env` file (not `false` or commented out)

### Issue: Connection timeout
**Solution:** Check internet connection and Supabase project status

### Issue: RLS policy violation
**Solution:** Make sure you're using `service_role` key (not anon key) in backend

---

## 📚 Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Supabase Python Client](https://github.com/supabase-community/supabase-py)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

## ✅ Integration Checklist

- [x] Created configuration system
- [x] Created database factory
- [x] Updated API routes
- [x] Updated study routes
- [x] Updated medical processor
- [x] Added Supabase support to pipeline
- [x] Created migration script
- [x] Updated requirements.txt
- [x] Created documentation

---

## 🎊 You're All Set!

Your application is now fully integrated with Supabase! 

**To use it:**
1. Make sure `.env` has `USE_SUPABASE=true`
2. Start your backend: `uvicorn src.fastapi_ocr_processor:app --reload`
3. Start your frontend: `cd frontend && npm start`
4. Upload documents and create studies!

**All data will now be stored in Supabase!** 🚀
