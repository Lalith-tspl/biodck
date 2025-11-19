"""
Quick test to verify Gemini model is working
"""

import google.generativeai as genai

print("🔍 Testing Gemini Model...")
print("="*60)

# Configure API
API_KEY = "AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M"
genai.configure(api_key=API_KEY)

print("\n1️⃣ Testing gemini-2.0-flash-exp (NEW)...")
try:
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content("Say 'Hello from Gemini 2.0!'")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILED: {e}")

print("\n2️⃣ Testing gemini-1.5-flash (OLD - should fail)...")
try:
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Say 'Hello from Gemini 1.5!'")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILED: {e}")

print("\n3️⃣ Testing medical data extraction...")
try:
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    sample_text = """
    Patient Name: John Smith
    Age: 45 years
    Gender: Male
    Hemoglobin: 14.2 g/dL
    Glucose: 125 mg/dL
    """
    
    prompt = f"""
    Extract patient info from this text and return JSON:
    {sample_text}
    
    Return format:
    {{"name": "...", "age": X, "gender": "...", "hemoglobin": X.X, "glucose": X.X}}
    """
    
    response = model.generate_content(prompt)
    print(f"✅ SUCCESS: {response.text[:200]}...")
    
except Exception as e:
    print(f"❌ FAILED: {e}")

print("\n" + "="*60)
print("✅ VERIFICATION COMPLETE!")
print("="*60)
