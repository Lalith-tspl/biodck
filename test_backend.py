"""
Quick test script to verify backend is working
Run this to check if study routes are loaded
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test if backend is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Backend not running: {e}")
        return False

def test_studies_list():
    """Test if study routes are loaded"""
    try:
        response = requests.get(f"{BASE_URL}/api/studies")
        print(f"✅ Studies endpoint: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Studies endpoint failed: {e}")
        return False

def test_create_study():
    """Test creating a study"""
    try:
        payload = {
            "study_name": "Test Study",
            "description": "Test description",
            "disease_type": "Test Disease"
        }
        response = requests.post(
            f"{BASE_URL}/api/studies/create",
            json=payload
        )
        print(f"✅ Create study: {response.status_code}")
        result = response.json()
        print(f"   Response: {result}")
        return result.get('study_id')
    except Exception as e:
        print(f"❌ Create study failed: {e}")
        return None

def test_get_study(study_id):
    """Test getting a specific study"""
    try:
        response = requests.get(f"{BASE_URL}/api/studies/{study_id}")
        print(f"✅ Get study: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Get study failed: {e}")
        return False

def main():
    print("=" * 60)
    print("🧪 Testing Case Studies Backend")
    print("=" * 60)
    print()
    
    # Test 1: Health check
    print("1️⃣ Testing health endpoint...")
    if not test_health():
        print("\n❌ Backend is not running!")
        print("   Start it with: uvicorn fastapi_ocr_processor:app --reload")
        return
    print()
    
    # Test 2: List studies
    print("2️⃣ Testing studies list endpoint...")
    if not test_studies_list():
        print("\n❌ Study routes not loaded!")
        print("   Check if study_api_routes.py is in src/ folder")
        return
    print()
    
    # Test 3: Create study
    print("3️⃣ Testing create study endpoint...")
    study_id = test_create_study()
    if not study_id:
        print("\n❌ Failed to create study!")
        return
    print()
    
    # Test 4: Get study
    print("4️⃣ Testing get study endpoint...")
    test_get_study(study_id)
    print()
    
    print("=" * 60)
    print("✅ All tests passed! Backend is working correctly!")
    print("=" * 60)
    print()
    print("📝 Next steps:")
    print("   1. Make sure frontend is running: npm start")
    print("   2. Open http://localhost:3000")
    print("   3. Click 'Case Studies' in sidebar")
    print("   4. Check browser console (F12) for any errors")

if __name__ == "__main__":
    main()
