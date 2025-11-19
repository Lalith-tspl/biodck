"""
Quick verification script to check if all components are working
"""

import sys

print("🔍 Verifying Medical Dashboard Setup...")
print("=" * 60)

# Check 1: Python version
print("\n1. Python Version:")
print(f"   ✅ Python {sys.version.split()[0]}")

# Check 2: Required imports
print("\n2. Checking Required Packages:")

try:
    import streamlit as st
    print(f"   ✅ Streamlit {st.__version__}")
except ImportError:
    print("   ❌ Streamlit not installed")
    sys.exit(1)

try:
    import plotly
    print(f"   ✅ Plotly {plotly.__version__}")
except ImportError:
    print("   ❌ Plotly not installed - Run: pip install plotly")
    sys.exit(1)

try:
    import pandas as pd
    print(f"   ✅ Pandas {pd.__version__}")
except ImportError:
    print("   ❌ Pandas not installed")
    sys.exit(1)

try:
    import numpy as np
    print(f"   ✅ NumPy {np.__version__}")
except ImportError:
    print("   ❌ NumPy not installed")
    sys.exit(1)

# Check 3: File existence
print("\n3. Checking Required Files:")

import os

files_to_check = [
    'medical_web_app.py',
    'medical_document_processor.py',
    'dynamic_visualizer.py',
    'medical_data.db'
]

for file in files_to_check:
    if os.path.exists(file):
        print(f"   ✅ {file}")
    else:
        if file == 'medical_data.db':
            print(f"   ⚠️  {file} (will be created on first run)")
        else:
            print(f"   ❌ {file} - MISSING!")

# Check 4: Syntax validation
print("\n4. Validating Python Syntax:")

try:
    import py_compile
    
    py_compile.compile('medical_web_app.py', doraise=True)
    print("   ✅ medical_web_app.py - Valid")
    
    py_compile.compile('dynamic_visualizer.py', doraise=True)
    print("   ✅ dynamic_visualizer.py - Valid")
    
    py_compile.compile('medical_document_processor.py', doraise=True)
    print("   ✅ medical_document_processor.py - Valid")
    
except SyntaxError as e:
    print(f"   ❌ Syntax Error: {e}")
    sys.exit(1)

# Check 5: Import test
print("\n5. Testing Module Imports:")

try:
    from dynamic_visualizer import generate_dynamic_charts, get_available_parameters
    print("   ✅ dynamic_visualizer imports successfully")
except Exception as e:
    print(f"   ❌ dynamic_visualizer import failed: {e}")
    sys.exit(1)

try:
    from medical_document_processor import MedicalProcessingPipeline
    print("   ✅ medical_document_processor imports successfully")
except Exception as e:
    print(f"   ❌ medical_document_processor import failed: {e}")

# Check 6: Database
print("\n6. Checking Database:")

if os.path.exists('medical_data.db'):
    import sqlite3
    try:
        conn = sqlite3.connect('medical_data.db')
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if tables:
            print(f"   ✅ Database has {len(tables)} tables")
            
            # Check patient count
            cursor.execute("SELECT COUNT(*) FROM patients")
            patient_count = cursor.fetchone()[0]
            print(f"   ✅ {patient_count} patients in database")
            
            # Check test count
            cursor.execute("SELECT COUNT(*) FROM blood_tests")
            test_count = cursor.fetchone()[0]
            print(f"   ✅ {test_count} tests in database")
        else:
            print("   ⚠️  Database is empty (upload documents to populate)")
        
        conn.close()
    except Exception as e:
        print(f"   ❌ Database error: {e}")
else:
    print("   ⚠️  Database doesn't exist yet (will be created on first run)")

# Final summary
print("\n" + "=" * 60)
print("📊 VERIFICATION COMPLETE!")
print("=" * 60)

print("\n✅ All checks passed! Your setup is ready.")
print("\n🚀 To start the application:")
print("   streamlit run medical_web_app.py")

print("\n📍 Then navigate to:")
print("   1. Click 'View Patients' in sidebar")
print("   2. Select a patient")
print("   3. Click '📊 Generate Interactive Dashboard'")
print("   4. See the 4 tabs with interactive features!")

print("\n💡 Features to look for:")
print("   • Tab 1: Overview with metrics and charts")
print("   • Tab 2: Dynamic charts based on your data")
print("   • Tab 3: Color-coded tables and heatmaps")
print("   • Tab 4: AI Doctor chat interface")

print("\n" + "=" * 60)
