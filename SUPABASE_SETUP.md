# 🚀 Supabase Migration Guide

Complete guide to migrate from SQLite to Supabase for the Medical Document Processing System.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Supabase Setup](#supabase-setup)
3. [Database Schema Creation](#database-schema-creation)
4. [Environment Configuration](#environment-configuration)
5. [Code Integration](#code-integration)
6. [Testing](#testing)
7. [Migration from SQLite](#migration-from-sqlite)
8. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

- Supabase account (free tier available at [supabase.com](https://supabase.com))
- Python 3.9+
- Existing project files

---

## 🏗️ Supabase Setup

### Step 1: Create Supabase Project

1. Go to [https://supabase.com](https://supabase.com)
2. Sign up or log in
3. Click **"New Project"**
4. Fill in:
   - **Project Name**: `medical-document-system`
   - **Database Password**: (save this securely!)
   - **Region**: Choose closest to your location
5. Click **"Create new project"**
6. Wait 2-3 minutes for project initialization

### Step 2: Get API Credentials

1. In your Supabase dashboard, go to **Settings** → **API**
2. Copy these values:
   - **Project URL**: `https://xxxxx.supabase.co`
   - **anon/public key**: `eyJhbGc...` (for frontend)
   - **service_role key**: `eyJhbGc...` (for backend - **keep secret!**)

---

## 🗄️ Database Schema Creation

### Step 1: Open SQL Editor

1. In Supabase dashboard, click **SQL Editor** (left sidebar)
2. Click **"New query"**

### Step 2: Run Schema SQL

1. Open the file `supabase_schema.sql` from your project
2. Copy ALL the SQL content
3. Paste into Supabase SQL Editor
4. Click **"Run"** (or press Ctrl+Enter)
5. Wait for completion (should see "Success" message)

### Step 3: Verify Tables

1. Go to **Table Editor** (left sidebar)
2. You should see all these tables:
   - ✅ patients
   - ✅ blood_tests
   - ✅ documents
   - ✅ document_sections
   - ✅ test_parameters
   - ✅ studies
   - ✅ study_groups
   - ✅ study_patients
   - ✅ study_parameters
   - ✅ study_analytics
   - ✅ study_files

---

## ⚙️ Environment Configuration

### Step 1: Create .env File

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and fill in your Supabase credentials:

```env
# ═══════════════════════════════════════════════════════════════
# SUPABASE CONFIGURATION
# ═══════════════════════════════════════════════════════════════

# Your Supabase Project URL
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co

# Your Supabase Service Role Key (from Settings > API)
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBxZGZ3...

# Your Supabase Anon Key (for frontend)
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBxZGZ3...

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

Or install all requirements:

```bash
pip install -r requirements.txt
```

---

## 🔌 Code Integration

### Option 1: Use Supabase Everywhere (Recommended)

Replace all database imports in your code:

**Before:**
```python
from src.medical_document_processor import MedicalDatabase
from src.study_database import StudyDatabaseManager

db = MedicalDatabase("medical_data.db")
study_db = StudyDatabaseManager("medical_data.db")
```

**After:**
```python
from src.supabase_database import get_supabase_db

db = get_supabase_db()
```

### Option 2: Hybrid Approach (SQLite + Supabase)

Keep SQLite for local development, use Supabase for production:

```python
import os
from dotenv import load_dotenv

load_dotenv()

if os.getenv("ENVIRONMENT") == "production":
    from src.supabase_database import get_supabase_db
    db = get_supabase_db()
else:
    from src.medical_document_processor import MedicalDatabase
    db = MedicalDatabase("medical_data.db")
```

---

## 🧪 Testing

### Test 1: Connection Test

Create a test file `test_supabase.py`:

```python
from src.supabase_database import get_supabase_db

# Test connection
db = get_supabase_db()
print("✅ Supabase connected!")

# Test patient creation
patient_id = db.create_patient(
    name="Test Patient",
    age=30,
    gender="Male",
    contact="test@example.com"
)
print(f"✅ Patient created: ID {patient_id}")

# Test patient retrieval
patient = db.get_patient(patient_id)
print(f"✅ Patient retrieved: {patient}")

# Test getting all patients
patients = db.get_all_patients()
print(f"✅ Total patients: {len(patients)}")
```

Run the test:
```bash
python test_supabase.py
```

### Test 2: Document Storage Test

```python
from src.supabase_database import get_supabase_db

db = get_supabase_db()

# Save markdown content
doc_id = db.save_document_markdown(
    patient_id=1,
    file_name="test_report.pdf",
    markdown_content="# Test Report\n\n## Patient Info\n\nName: John Doe",
    file_type="pdf"
)
print(f"✅ Document saved: ID {doc_id}")

# Retrieve markdown
markdown = db.get_document_markdown(doc_id)
print(f"✅ Retrieved markdown:\n{markdown}")
```

---

## 🔄 Migration from SQLite

If you have existing SQLite data, here's how to migrate:

### Step 1: Export SQLite Data

Create `migrate_to_supabase.py`:

```python
import sqlite3
import pandas as pd
from src.supabase_database import get_supabase_db

# Connect to SQLite
sqlite_conn = sqlite3.connect("medical_data.db")

# Connect to Supabase
supabase_db = get_supabase_db()

# Migrate patients
print("Migrating patients...")
patients = pd.read_sql("SELECT * FROM patients", sqlite_conn)
for _, patient in patients.iterrows():
    try:
        supabase_db.create_patient(
            name=patient['name'],
            age=int(patient['age']) if pd.notna(patient['age']) else None,
            gender=patient['gender'],
            contact=patient.get('contact')
        )
        print(f"✅ Migrated patient: {patient['name']}")
    except Exception as e:
        print(f"❌ Error migrating patient {patient['name']}: {e}")

# Migrate blood tests
print("\nMigrating blood tests...")
tests = pd.read_sql("SELECT * FROM blood_tests", sqlite_conn)
for _, test in tests.iterrows():
    try:
        test_data = {
            'hemoglobin': test.get('hemoglobin'),
            'wbc_count': test.get('wbc_count'),
            'rbc_count': test.get('rbc_count'),
            # ... add other fields
        }
        supabase_db.create_blood_test(
            patient_id=test['patient_id'],
            test_date=test['test_date'],
            test_data=test_data
        )
        print(f"✅ Migrated test ID: {test['test_id']}")
    except Exception as e:
        print(f"❌ Error migrating test {test['test_id']}: {e}")

print("\n✅ Migration complete!")
sqlite_conn.close()
```

Run migration:
```bash
python migrate_to_supabase.py
```

---

## 🎯 What Gets Stored in Supabase

### ✅ Stored in Supabase:
- Patient information
- Blood test results
- Test parameters (all biomarkers)
- **Markdown extracted content** from documents
- Document structure (sections, headers, tables)
- Study information
- Study groups and patient assignments
- Analytics results

### ❌ NOT Stored in Supabase:
- Original PDF files
- Original image files
- Uploaded documents (binary data)

### 📁 Local Storage:
PDFs and documents are stored locally in `./local_storage/` folder.

---

## 🔍 Verifying Data in Supabase

### Method 1: Table Editor

1. Go to **Table Editor** in Supabase dashboard
2. Click on any table (e.g., `patients`)
3. View all rows and data

### Method 2: SQL Editor

Run queries to check data:

```sql
-- Count patients
SELECT COUNT(*) FROM patients;

-- View recent patients
SELECT * FROM patients ORDER BY created_at DESC LIMIT 10;

-- View patient with tests
SELECT 
    p.name,
    p.age,
    COUNT(bt.test_id) as test_count
FROM patients p
LEFT JOIN blood_tests bt ON p.patient_id = bt.patient_id
GROUP BY p.patient_id;

-- View markdown documents
SELECT 
    d.file_name,
    LENGTH(d.markdown_content) as content_length,
    d.uploaded_at
FROM documents d
ORDER BY d.uploaded_at DESC;
```

---

## 🐛 Troubleshooting

### Issue 1: "Missing Supabase credentials"

**Solution:**
- Make sure `.env` file exists in project root
- Check that `SUPABASE_URL` and `SUPABASE_SERVICE_KEY` are set
- Restart your application after adding credentials

### Issue 2: "Connection refused" or timeout

**Solution:**
- Check your internet connection
- Verify Supabase project is active (not paused)
- Check if your IP is allowed (Supabase → Settings → Database → Connection Pooling)

### Issue 3: "Row Level Security policy violation"

**Solution:**
- The SQL schema includes RLS policies
- Make sure you're using the `service_role` key (not anon key) in backend
- Or disable RLS for testing:
  ```sql
  ALTER TABLE patients DISABLE ROW LEVEL SECURITY;
  ```

### Issue 4: "Table does not exist"

**Solution:**
- Run the `supabase_schema.sql` again in SQL Editor
- Check for any SQL errors in the execution log

### Issue 5: Slow queries

**Solution:**
- Add indexes (already included in schema)
- Use connection pooling
- Optimize queries with `select()` to only fetch needed columns

---

## 📊 Performance Tips

1. **Use select() wisely**: Only fetch columns you need
   ```python
   # Bad
   result = db.client.table("patients").select("*").execute()
   
   # Good
   result = db.client.table("patients").select("patient_id, name, age").execute()
   ```

2. **Batch operations**: Insert multiple rows at once
   ```python
   # Insert 100 parameters at once instead of 100 separate calls
   db.client.table("test_parameters").insert(data_list).execute()
   ```

3. **Use RPC for complex queries**: Create PostgreSQL functions for complex joins

4. **Cache frequently accessed data**: Store in memory for repeated access

---

## 🎉 Success Checklist

- [ ] Supabase project created
- [ ] Database schema executed successfully
- [ ] All tables visible in Table Editor
- [ ] `.env` file configured with credentials
- [ ] Dependencies installed (`supabase`, `python-dotenv`)
- [ ] Connection test passed
- [ ] Patient creation test passed
- [ ] Document markdown storage test passed
- [ ] (Optional) SQLite data migrated

---

## 📚 Additional Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Supabase Python Client](https://github.com/supabase-community/supabase-py)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

## 🆘 Need Help?

If you encounter issues:
1. Check the Supabase logs (Dashboard → Logs)
2. Review the Python error traceback
3. Check `.env` file configuration
4. Verify SQL schema was executed completely

---

**🎊 Congratulations! Your system is now powered by Supabase!**
