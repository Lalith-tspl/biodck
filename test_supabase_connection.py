"""
═══════════════════════════════════════════════════════════════
SUPABASE CONNECTION TEST
Quick test to verify Supabase integration is working
═══════════════════════════════════════════════════════════════
"""

import sys
from datetime import date

def test_configuration():
    """Test 1: Configuration loading"""
    print("\n" + "="*60)
    print("TEST 1: Configuration Loading")
    print("="*60)
    
    try:
        from src.config import USE_SUPABASE, SUPABASE_URL, GEMINI_API_KEY, ENVIRONMENT
        print(f"✅ Configuration loaded successfully")
        print(f"   Environment: {ENVIRONMENT}")
        print(f"   USE_SUPABASE: {USE_SUPABASE}")
        print(f"   SUPABASE_URL: {SUPABASE_URL[:30]}..." if SUPABASE_URL else "   SUPABASE_URL: Not set")
        print(f"   GEMINI_API_KEY: {'Set' if GEMINI_API_KEY else 'Not set'}")
        return True
    except Exception as e:
        print(f"❌ Configuration loading failed: {e}")
        return False


def test_database_connection():
    """Test 2: Database connection"""
    print("\n" + "="*60)
    print("TEST 2: Database Connection")
    print("="*60)
    
    try:
        from src.database_factory import get_database
        db = get_database()
        print(f"✅ Database connection established")
        print(f"   Database type: {'Supabase' if hasattr(db, 'client') else 'SQLite'}")
        return True, db
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False, None


def test_patient_operations(db):
    """Test 3: Patient CRUD operations"""
    print("\n" + "="*60)
    print("TEST 3: Patient Operations")
    print("="*60)
    
    try:
        # Create patient
        print("Creating test patient...")
        patient_id = db.create_patient(
            name="Test Patient (Supabase Test)",
            age=35,
            gender="Male",
            contact="test@supabase.com"
        )
        print(f"✅ Patient created with ID: {patient_id}")
        
        # Retrieve patient
        print("Retrieving patient...")
        patient = db.get_patient(patient_id)
        if patient:
            print(f"✅ Patient retrieved: {patient.get('name', 'Unknown')}")
        else:
            print("❌ Patient retrieval failed")
            return False
        
        # Get all patients
        print("Getting all patients...")
        patients = db.get_all_patients()
        print(f"✅ Total patients in database: {len(patients)}")
        
        return True
    except Exception as e:
        print(f"❌ Patient operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_blood_test_operations(db, patient_id):
    """Test 4: Blood test operations"""
    print("\n" + "="*60)
    print("TEST 4: Blood Test Operations")
    print("="*60)
    
    try:
        # Create blood test
        print("Creating test blood test...")
        test_data = {
            'hemoglobin': 14.5,
            'wbc_count': 7500,
            'glucose': 95,
            'cholesterol': 180
        }
        test_id = db.create_blood_test(
            patient_id=patient_id,
            test_date=date.today(),
            test_data=test_data
        )
        print(f"✅ Blood test created with ID: {test_id}")
        
        # Get patient tests
        print("Retrieving patient tests...")
        tests = db.get_patient_tests(patient_id)
        print(f"✅ Patient has {len(tests)} test(s)")
        
        return True, test_id
    except Exception as e:
        print(f"❌ Blood test operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_document_operations(db, patient_id):
    """Test 5: Document markdown storage"""
    print("\n" + "="*60)
    print("TEST 5: Document Markdown Storage")
    print("="*60)
    
    try:
        # Save markdown
        print("Saving document markdown...")
        markdown_content = """# Test Blood Report

## Patient Information
- Name: Test Patient
- Age: 35
- Gender: Male

## Test Results

| Parameter | Value | Unit | Reference Range |
|-----------|-------|------|-----------------|
| Hemoglobin | 14.5 | g/dL | 13.0-17.0 |
| WBC Count | 7500 | cells/μL | 4000-11000 |

## Interpretation
All values within normal range.
"""
        doc_id = db.save_document_markdown(
            patient_id=patient_id,
            file_name="test_report.pdf",
            markdown_content=markdown_content,
            file_type="pdf"
        )
        print(f"✅ Document markdown saved with ID: {doc_id}")
        
        # Retrieve markdown
        print("Retrieving document markdown...")
        retrieved_markdown = db.get_document_markdown(doc_id)
        if retrieved_markdown:
            print(f"✅ Markdown retrieved ({len(retrieved_markdown)} characters)")
        else:
            print("❌ Markdown retrieval failed")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Document operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_study_operations(db):
    """Test 6: Study management"""
    print("\n" + "="*60)
    print("TEST 6: Study Management")
    print("="*60)
    
    try:
        # Create study
        print("Creating test study...")
        study_data = {
            'study_name': 'Test Study (Supabase Test)',
            'description': 'Testing Supabase integration',
            'disease_type': 'General Health',
            'status': 'active'
        }
        study_id = db.create_study(study_data)
        print(f"✅ Study created with ID: {study_id}")
        
        # Get study
        print("Retrieving study...")
        study = db.get_study(study_id)
        if study:
            print(f"✅ Study retrieved: {study.get('study_name', 'Unknown')}")
        else:
            print("❌ Study retrieval failed")
            return False
        
        # Get all studies
        print("Getting all studies...")
        studies = db.get_all_studies()
        print(f"✅ Total studies in database: {len(studies)}")
        
        return True
    except Exception as e:
        print(f"❌ Study operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 SUPABASE INTEGRATION TEST SUITE")
    print("="*60)
    print("This will test all Supabase operations")
    print("="*60)
    
    results = []
    
    # Test 1: Configuration
    results.append(("Configuration", test_configuration()))
    
    # Test 2: Database connection
    success, db = test_database_connection()
    results.append(("Database Connection", success))
    
    if not success or db is None:
        print("\n❌ Cannot proceed without database connection")
        print_summary(results)
        return
    
    # Test 3: Patient operations
    patient_success = test_patient_operations(db)
    results.append(("Patient Operations", patient_success))
    
    if patient_success:
        # Get the patient ID we just created
        patients = db.get_all_patients()
        if not patients.empty:
            patient_id = patients.iloc[0]['patient_id']
            
            # Test 4: Blood test operations
            test_success, test_id = test_blood_test_operations(db, patient_id)
            results.append(("Blood Test Operations", test_success))
            
            # Test 5: Document operations
            doc_success = test_document_operations(db, patient_id)
            results.append(("Document Operations", doc_success))
    
    # Test 6: Study operations
    study_success = test_study_operations(db)
    results.append(("Study Operations", study_success))
    
    # Print summary
    print_summary(results)


def print_summary(results):
    """Print test summary"""
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status:10s} {test_name}")
    
    print("="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Supabase integration is working perfectly!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
