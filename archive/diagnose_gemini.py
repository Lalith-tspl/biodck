"""
Diagnose why Gemini extraction is failing
"""

import google.generativeai as genai
import time

API_KEY = "AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M"
genai.configure(api_key=API_KEY)

print("="*70)
print("🔍 DIAGNOSING GEMINI API ISSUE")
print("="*70)

# Test 1: List available models
print("\n1️⃣ Checking available models...")
try:
    models = genai.list_models()
    print("✅ Available models:")
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"   • {model.name}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Try simple request with gemini-2.0-flash-exp
print("\n2️⃣ Testing gemini-2.0-flash-exp...")
try:
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content("Say OK")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILED: {e}")

# Test 3: Try with gemini-1.5-flash-latest
print("\n3️⃣ Testing gemini-1.5-flash-latest...")
try:
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    response = model.generate_content("Say OK")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILED: {e}")

# Test 4: Try with gemini-1.5-pro-latest
print("\n4️⃣ Testing gemini-1.5-pro-latest...")
try:
    model = genai.GenerativeModel('gemini-1.5-pro-latest')
    response = model.generate_content("Say OK")
    print(f"✅ SUCCESS: {response.text}")
except Exception as e:
    print(f"❌ FAILED: {e}")

# Test 5: Check if we can extract from sample medical text
print("\n5️⃣ Testing medical data extraction...")
sample_text = """
Patient Name: John Smith
Age: 45 years
Gender: Male
Hemoglobin: 14.2 g/dL
Glucose: 125 mg/dL
"""

# Try each working model
for model_name in ['gemini-1.5-flash-latest', 'gemini-1.5-pro-latest', 'gemini-2.0-flash-exp']:
    print(f"\n   Testing with {model_name}...")
    try:
        model = genai.GenerativeModel(model_name)
        prompt = f"""Extract patient info from this text as JSON:
{sample_text}

Return only JSON: {{"name": "...", "age": X, "gender": "..."}}"""
        
        response = model.generate_content(prompt)
        print(f"   ✅ {model_name} works!")
        print(f"   Response: {response.text[:100]}...")
        break
    except Exception as e:
        print(f"   ❌ {model_name} failed: {str(e)[:100]}...")
        time.sleep(2)  # Wait between attempts

print("\n" + "="*70)
print("✅ DIAGNOSIS COMPLETE")
print("="*70)
