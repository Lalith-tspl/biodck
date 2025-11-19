# 🔍 Debug Case Studies - Not Working

## Quick Checks

### 1. Is Backend Running?
```powershell
# Check if backend is running
curl http://localhost:8000/health
```

**Expected:** `{"status":"healthy","timestamp":...}`

If not working, start backend:
```powershell
cd "c:\Users\Lalith\data model\data-extract4e3\src"
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

Look for these lines in console:
```
✅ Medical API routes loaded
✅ Study management API routes loaded
```

### 2. Test Study API Directly
```powershell
# Test if study routes work
curl http://localhost:8000/api/studies
```

**Expected:** `[]` (empty array) or list of studies

### 3. Check Browser Console
1. Open browser DevTools (F12)
2. Go to Console tab
3. Click "Case Studies" in sidebar
4. Look for errors

**Common errors:**
- `Failed to fetch` → Backend not running
- `CORS error` → CORS not configured
- `404 Not Found` → Routes not loaded
- `Network error` → Wrong URL

### 4. Check Network Tab
1. Open DevTools → Network tab
2. Click "Case Studies"
3. Look for request to `http://localhost:8000/api/studies`
4. Check status code:
   - ✅ 200 = Working
   - ❌ 404 = Route not found
   - ❌ 500 = Server error
   - ❌ Failed = Backend not running

## Common Issues & Fixes

### Issue 1: Backend Not Running
**Symptom:** Nothing happens, console shows "Failed to fetch"

**Fix:**
```powershell
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
```

### Issue 2: Study Routes Not Loaded
**Symptom:** 404 error for `/api/studies`

**Check backend console for:**
```
⚠️ Study management API routes not loaded: No module named 'study_api_routes'
```

**Fix:**
1. Make sure `study_api_routes.py` is in `src/` folder
2. Make sure `study_database.py` is in `src/` folder
3. Make sure `study_analytics.py` is in `src/` folder
4. Restart backend

### Issue 3: Import Errors
**Symptom:** Backend crashes on startup

**Check for missing dependencies:**
```powershell
pip install scipy numpy pandas matplotlib seaborn google-generativeai
```

### Issue 4: Database Not Initialized
**Symptom:** 500 error when creating study

**Fix:**
```python
# Backend should auto-create tables
# But if not, run this in Python:
from study_database import StudyDatabaseManager
db = StudyDatabaseManager("medical_web_data.db")
# Tables created automatically
```

### Issue 5: CORS Error
**Symptom:** Browser console shows CORS error

**Check in `fastapi_ocr_processor.py`:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Should be present
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Issue 6: Frontend Not Updated
**Symptom:** Old code still running

**Fix:**
```powershell
cd frontend
# Clear cache and restart
rm -rf node_modules/.cache
npm start
```

### Issue 7: Modal Not Closing
**Symptom:** Create Study modal stuck open

**Fix:** Check browser console for errors in CreateStudyModal

### Issue 8: Buttons Not Clickable
**Symptom:** Clicking buttons does nothing

**Possible causes:**
1. JavaScript error preventing event handlers
2. CSS z-index issue (modal behind something)
3. Event handler not attached

**Check:**
- Browser console for errors
- React DevTools for component state
- Network tab for API calls

## Step-by-Step Debug Process

### Step 1: Verify Backend
```powershell
# Terminal 1 - Start backend
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Test API
curl http://localhost:8000/api/studies
```

### Step 2: Verify Frontend
```powershell
cd frontend
npm start
```

### Step 3: Open Browser DevTools
1. Press F12
2. Go to Console tab
3. Clear console
4. Click "Case Studies" in sidebar
5. Watch for errors

### Step 4: Check Network Requests
1. DevTools → Network tab
2. Click "Case Studies"
3. Look for:
   - `GET http://localhost:8000/api/studies`
   - Status should be 200
   - Response should be JSON array

### Step 5: Test Each Button
1. **Create Study Button:**
   - Should open modal
   - Check console for errors
   
2. **Study Card Click:**
   - Should navigate to workspace
   - Check console for errors

3. **Upload Data Button:**
   - Should open file picker
   - Check console for errors

4. **Create Group Button:**
   - Should open modal
   - Check console for errors

5. **Generate Insights Button:**
   - Should make API call
   - Check Network tab

## Manual Test Script

Run this in browser console when on Case Studies page:

```javascript
// Test if components are loaded
console.log('Active Tab:', document.querySelector('[class*="border-blue"]')?.textContent);

// Test API connection
fetch('http://localhost:8000/api/studies')
  .then(r => r.json())
  .then(data => console.log('Studies:', data))
  .catch(err => console.error('API Error:', err));

// Test if React state is working
// (This requires React DevTools)
```

## Quick Fix Checklist

- [ ] Backend is running on port 8000
- [ ] Can access http://localhost:8000/health
- [ ] Can access http://localhost:8000/api/studies
- [ ] Frontend is running on port 3000
- [ ] Browser console shows no errors
- [ ] Network tab shows successful API calls
- [ ] Case Studies tab is visible in sidebar
- [ ] Clicking Case Studies changes the view

## If Nothing Works

### Nuclear Option - Fresh Start:

```powershell
# 1. Stop everything (Ctrl+C in both terminals)

# 2. Restart backend
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000

# 3. In new terminal, restart frontend
cd frontend
npm start

# 4. Clear browser cache
# Chrome: Ctrl+Shift+Delete → Clear cache
# Or use Incognito mode

# 5. Open http://localhost:3000
# 6. Open DevTools (F12)
# 7. Click Case Studies
# 8. Check Console and Network tabs
```

## Expected Behavior

### When Working Correctly:

1. **Click "Case Studies" in sidebar:**
   - View changes to show study gallery
   - Network request to `/api/studies` (status 200)
   - Shows "No studies yet" or list of studies

2. **Click "Create New Study":**
   - Modal opens
   - Form is visible and editable

3. **Fill form and click "Create Study":**
   - Network request to `/api/studies/create` (status 200)
   - Modal closes
   - Navigates to new study workspace

4. **In study workspace:**
   - Shows study name and tabs
   - All tabs are clickable
   - Stats show 0s initially

5. **Click "Upload Data":**
   - File picker opens
   - Select file
   - Network request to `/api/studies/{id}/upload`
   - Stats update

## Get Help

If still not working, provide:
1. Backend console output
2. Browser console errors
3. Network tab screenshot
4. Which button specifically not working

This will help identify the exact issue!
