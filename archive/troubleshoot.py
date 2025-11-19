"""
Quick Test - Check Your Document
Run this to see what's wrong with the extraction
"""

print("""
╔════════════════════════════════════════════════════════════╗
║   TROUBLESHOOTING: Why Data Wasn't Extracted              ║
╚════════════════════════════════════════════════════════════╝

Common reasons for "Unknown" patient data:

1. 📄 DOCUMENT ISSUES:
   ❌ Empty or blank PDF
   ❌ Encrypted/password-protected PDF
   ❌ Poor scan quality (blurry, low resolution)
   ❌ Not a blood test report (wrong document type)

2. 🔍 OCR ISSUES:
   ❌ Text is too small
   ❌ Handwritten text (not supported well)
   ❌ Complex layout
   ❌ Document has only images

3. 🤖 AI ISSUES:
   ❌ Text extracted but format not recognized
   ❌ Medical terminology not standard
   ❌ Document language not English
   ❌ API connection issue

════════════════════════════════════════════════════════════

🔧 QUICK FIXES:

1. Test OCR extraction first:
   python diagnose_document.py your_file.pdf
   
   This will show you exactly what text was extracted.

2. Check the file:
   • Can you open and read it normally?
   • Is the text selectable (native PDF) or image-based (scanned)?
   • Is it encrypted?

3. Try the sample data generator:
   python generate_sample_data.py
   
   This creates perfect test documents that always work.

4. Manual check what was extracted:
   • Look at the Streamlit terminal output
   • Check if it shows "Extracted X characters"
   • If X is 0 or very small, OCR failed

════════════════════════════════════════════════════════════

📊 TEST WITH KNOWN GOOD DOCUMENT:

Want to verify the system works? Generate sample data:
""")

import subprocess
import sys

choice = input("\n🎯 Generate sample blood test reports now? (yes/no): ").strip().lower()

if choice in ['yes', 'y']:
    print("\n🔄 Generating sample data...")
    try:
        subprocess.run([sys.executable, "generate_sample_data.py"], check=True)
        print("\n✅ Sample reports generated!")
        print("📁 Check the 'sample_reports' folder")
        print("\n💡 Now try uploading one of these files in Streamlit")
    except FileNotFoundError:
        print("\n⚠️  generate_sample_data.py not found")
        print("   You need reportlab: pip install reportlab")
    except Exception as e:
        print(f"\n❌ Error: {e}")
else:
    print("\n📋 Manual diagnosis steps:")
    print("\n1. Run: python diagnose_document.py <your_file.pdf>")
    print("2. Check what text was extracted")
    print("3. Verify it contains patient info and test values")
    print("\n4. If extraction is good but AI failed:")
    print("   • Check internet connection")
    print("   • Verify Gemini API key is valid")
    print("   • Check API quota limits")

print("\n" + "="*60)
print("📧 Need more help?")
print("="*60)
print("\n1. Check PROCESSING_EXPLAINED.md for timing info")
print("2. Check TROUBLESHOOTING.md for common issues")
print("3. Run test_system.py to verify installation")
print("\n" + "="*60)
