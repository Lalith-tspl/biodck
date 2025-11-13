"""
System Verification Script
Tests if all components are properly installed and working
"""

import sys
import importlib

def test_imports():
    """Test if all required packages are installed"""
    print("\n" + "="*60)
    print("🧪 TESTING PACKAGE INSTALLATIONS")
    print("="*60 + "\n")
    
    required_packages = {
        'docling': 'Docling (OCR)',
        'pandas': 'Pandas (Data processing)',
        'matplotlib': 'Matplotlib (Visualization)',
        'seaborn': 'Seaborn (Visualization)',
        'PIL': 'Pillow (Image processing)',
        'fitz': 'PyMuPDF (PDF processing)',
        'openpyxl': 'OpenPyXL (Excel export)',
        'google.generativeai': 'Google Gemini AI',
        'sklearn': 'Scikit-learn (ML)',
        'streamlit': 'Streamlit (Web interface)',
    }
    
    results = {}
    
    for package, name in required_packages.items():
        try:
            importlib.import_module(package)
            results[name] = True
            print(f"✅ {name:30s} - Installed")
        except ImportError:
            results[name] = False
            print(f"❌ {name:30s} - NOT INSTALLED")
    
    return results

def test_files():
    """Test if all system files exist"""
    print("\n" + "="*60)
    print("📁 TESTING SYSTEM FILES")
    print("="*60 + "\n")
    
    import os
    
    required_files = {
        'medical_document_processor.py': 'Main processing engine',
        'medical_web_app.py': 'Web interface',
        'Medical_Document_Upload.ipynb': 'Jupyter notebook',
        'quick_start_demo.py': 'Quick demo script',
        'generate_sample_data.py': 'Sample data generator',
        'requirements.txt': 'Package requirements',
        'README.md': 'Documentation',
        'SETUP_GUIDE.md': 'Setup instructions',
    }
    
    results = {}
    
    for file, description in required_files.items():
        if os.path.exists(file):
            results[file] = True
            print(f"✅ {description:30s} - Found")
        else:
            results[file] = False
            print(f"❌ {description:30s} - NOT FOUND")
    
    return results

def test_gemini_api():
    """Test Gemini API connection"""
    print("\n" + "="*60)
    print("🤖 TESTING GEMINI AI CONNECTION")
    print("="*60 + "\n")
    
    try:
        import google.generativeai as genai
        from medical_document_processor import GEMINI_API_KEY
        
        print("Configuring API...")
        genai.configure(api_key=GEMINI_API_KEY)
        
        print("Testing connection...")
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Hello, respond with just 'OK'")
        
        if response.text:
            print(f"✅ Gemini AI - Connected successfully")
            print(f"   Response: {response.text.strip()}")
            return True
        else:
            print(f"⚠️  Gemini AI - Connected but no response")
            return False
            
    except Exception as e:
        print(f"❌ Gemini AI - Connection failed")
        print(f"   Error: {str(e)}")
        return False

def test_docling():
    """Test Docling initialization"""
    print("\n" + "="*60)
    print("📄 TESTING DOCLING OCR")
    print("="*60 + "\n")
    
    try:
        from docling.document_converter import DocumentConverter
        
        print("Initializing Docling...")
        converter = DocumentConverter()
        
        print("✅ Docling - Initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Docling - Initialization failed")
        print(f"   Error: {str(e)}")
        return False

def test_database():
    """Test database creation"""
    print("\n" + "="*60)
    print("💾 TESTING DATABASE")
    print("="*60 + "\n")
    
    try:
        from medical_document_processor import MedicalDatabase
        
        print("Creating test database...")
        db = MedicalDatabase(db_path="test_verification.db")
        
        print("Inserting test patient...")
        patient_id = db.insert_patient("Test Patient", 30, "M", "test@example.com")
        
        print("Querying database...")
        patients = db.get_all_patients()
        
        if len(patients) == 1:
            print(f"✅ Database - Working correctly")
            print(f"   Test patient created: ID {patient_id}")
            
            # Cleanup
            db.close()
            import os
            os.remove("test_verification.db")
            
            return True
        else:
            print(f"⚠️  Database - Issue with queries")
            return False
            
    except Exception as e:
        print(f"❌ Database - Test failed")
        print(f"   Error: {str(e)}")
        return False

def generate_report(results):
    """Generate final report"""
    print("\n" + "="*60)
    print("📊 VERIFICATION REPORT")
    print("="*60 + "\n")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("🎉 ALL TESTS PASSED!")
        print("\n✅ Your system is ready to use!")
        print("\n🚀 Quick Start Options:")
        print("   1. streamlit run medical_web_app.py")
        print("   2. python quick_start_demo.py")
        print("   3. jupyter notebook Medical_Document_Upload.ipynb")
        
    else:
        print("⚠️  SOME TESTS FAILED")
        print("\n❌ Issues found:")
        
        for test_name, passed in results.items():
            if not passed:
                print(f"   • {test_name}")
        
        print("\n💡 Solutions:")
        print("   1. Install missing packages:")
        print("      pip install -r requirements.txt")
        print("   2. Check internet connection (for Gemini AI)")
        print("   3. Restart Python/Terminal")
        print("   4. Review SETUP_GUIDE.md")
    
    print("\n" + "="*60)

def main():
    """Run all tests"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   MEDICAL DOCUMENT PROCESSOR - SYSTEM VERIFICATION         ║
    ║   Testing all components...                                ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    results = {}
    
    # Test 1: Package installations
    package_results = test_imports()
    results.update(package_results)
    
    # Test 2: System files
    file_results = test_files()
    # Don't fail if optional files missing
    
    # Test 3: Gemini API
    gemini_ok = test_gemini_api()
    results['Gemini AI Connection'] = gemini_ok
    
    # Test 4: Docling
    docling_ok = test_docling()
    results['Docling OCR'] = docling_ok
    
    # Test 5: Database
    db_ok = test_database()
    results['SQLite Database'] = db_ok
    
    # Generate report
    generate_report(results)
    
    # Return exit code
    return 0 if all(results.values()) else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
