# Place Your React Component Here

## Instructions

1. **Copy your full React component code** (the one you provided)

2. **Create the file:** `src/MedicalDashboard.jsx`

3. **Add these imports at the top:**
```javascript
import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, ... } from 'recharts';
import { Upload, Users, Activity, ... } from 'lucide-react';
import { api } from './api';  // ← ADD THIS LINE
```

4. **Remove all simulated data and replace with API calls:**

### Example Replacements:

#### Get Patients (Remove Mock Data)
```javascript
// REMOVE THIS:
const patients = [
  { id: 'P001', name: 'John Doe', ... }
];

// REPLACE WITH:
const [patients, setPatients] = useState([]);

useEffect(() => {
  loadPatients();
}, []);

const loadPatients = async () => {
  try {
    const response = await api.getPatients();
    setPatients(response.data);
  } catch (error) {
    console.error('Failed to load patients:', error);
  }
};
```

#### File Upload (Replace Simulation)
```javascript
const handleFileUpload = async (e) => {
  const files = Array.from(e.target.files);
  
  for (const file of files) {
    const fileObj = {
      file,
      id: Date.now() + Math.random(),
      status: 'uploading',
      progress: 0,
      extractedParams: []
    };
    
    setUploadedFiles(prev => [...prev, fileObj]);
    
    try {
      // Real API call
      const response = await api.processDocument(file);
      
      if (response.data.success) {
        // Update file status
        setUploadedFiles(prev => prev.map(f => 
          f.id === fileObj.id 
            ? { 
                ...f, 
                status: 'completed', 
                progress: 100,
                extractedParams: response.data.extracted_parameters 
              }
            : f
        ));
        
        // Refresh data
        await loadPatients();
        await loadStats();
      }
    } catch (error) {
      console.error('Upload failed:', error);
      setUploadedFiles(prev => prev.map(f => 
        f.id === fileObj.id ? { ...f, status: 'error', progress: 0 } : f
      ));
    }
  }
};
```

#### Load Stats
```javascript
const [stats, setStats] = useState({
  totalPatients: 0,
  totalTests: 0,
  avgAge: 0,
  processed: 0,
  uniqueParameters: 0
});

const loadStats = async () => {
  try {
    const response = await api.getStats();
    setStats(response.data);
  } catch (error) {
    console.error('Failed to load stats:', error);
  }
};

useEffect(() => {
  loadStats();
}, []);
```

#### Load Chart Data for Patient
```javascript
const loadPatientChartData = async (patientId) => {
  try {
    const response = await api.getPatientChartData(patientId);
    setDynamicTestData(response.data.data);
    setAvailableParameters(response.data.parameters);
  } catch (error) {
    console.error('Failed to load chart data:', error);
  }
};

// Call when patient is selected
useEffect(() => {
  if (selectedPatient) {
    loadPatientChartData(selectedPatient.id);
  }
}, [selectedPatient]);
```

#### Export Functions
```javascript
const handleExportExcel = async () => {
  try {
    const response = await api.exportExcel();
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `medical_export_${new Date().toISOString()}.xlsx`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  } catch (error) {
    console.error('Export failed:', error);
  }
};
```

## Key Changes Summary

1. **Remove all mock/simulated data arrays**
2. **Add `useState` hooks for data**
3. **Add `useEffect` hooks to load data on mount**
4. **Replace `simulateProcessing` with real `api.processDocument` calls**
5. **Remove `generateRandomParameters` - use real extracted data**
6. **Update reference ranges from backend if available**

## Available API Functions (from api.js)

- `api.getStats()` - System statistics
- `api.getPatients()` - All patients
- `api.getPatientDetails(id)` - Patient details
- `api.getPatientChartData(id)` - Chart data
- `api.processDocument(file)` - Upload & process
- `api.exportExcel()` - Export all data
- `api.getAvailableParameters()` - All parameters

## Testing

1. Start backend: Run `start_backend.bat`
2. Install frontend deps: `cd frontend && npm install`
3. Start frontend: `npm start`
4. Upload a document and watch real data flow!

## Need Help?

Check `SETUP_INSTRUCTIONS.md` in the project root for detailed setup guide.
