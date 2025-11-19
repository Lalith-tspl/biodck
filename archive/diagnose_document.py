"""
Diagnostic Tool - Check What's Being Extracted
Run this to see exactly what Docling extracts from your document
"""

from medical_document_processor import DocumentProcessor
import sys

def diagnose_document(file_path: str):
    """
    Test OCR extraction and show results
    """
    print(f"\n{'='*60}")
    print(f"🔍 DOCUMENT DIAGNOSIS")
    print(f"{'='*60}")
    print(f"File: {file_path}\n")
    
    # Initialize processor
    print("Initializing OCR engine...")
    processor = DocumentProcessor()
    
    # Process document
    print(f"\nProcessing document...")
    result = processor.process_document(file_path)
    
    # Show results
    print(f"\n{'='*60}")
    print(f"📊 EXTRACTION RESULTS")
    print(f"{'='*60}\n")
    
    if not result['success']:
        print(f"❌ Processing failed!")
        print(f"Error: {result.get('error', 'Unknown error')}")
        return
    
    text = result['text']
    
    print(f"✅ Status: Success")
    print(f"📏 Text length: {len(text)} characters")
    print(f"📄 Pages: {result.get('num_pages', 'Unknown')}")
    print(f"📊 Tables: {len(result.get('tables', []))}")
    
    print(f"\n{'='*60}")
    print(f"📝 EXTRACTED TEXT")
    print(f"{'='*60}\n")
    
    if len(text) == 0:
        print("❌ NO TEXT EXTRACTED!")
        print("\n💡 Possible reasons:")
        print("   1. Document is empty")
        print("   2. Document is encrypted")
        print("   3. Image quality is too poor")
        print("   4. OCR failed to detect text")
    elif len(text) < 100:
        print(f"⚠️  Very little text extracted ({len(text)} chars)")
        print(f"\nExtracted text:\n{text}")
    else:
        print(f"First 500 characters:\n")
        print(text[:500])
        print(f"\n... (showing first 500 of {len(text)} chars)")
    
    # Check for medical keywords
    print(f"\n{'='*60}")
    print(f"🔬 MEDICAL CONTENT DETECTION")
    print(f"{'='*60}\n")
    
    medical_keywords = {
        'Patient info': ['patient', 'name:', 'age:', 'gender:', 'male', 'female'],
        'Blood tests': ['hemoglobin', 'glucose', 'cholesterol', 'wbc', 'rbc', 'platelet'],
        'Lab info': ['laboratory', 'lab', 'report', 'test date', 'specimen'],
        'Values': ['mg/dl', 'g/dl', 'mmol/l', 'cells/μl']
    }
    
    text_lower = text.lower()
    found_categories = []
    
    for category, keywords in medical_keywords.items():
        found = [kw for kw in keywords if kw in text_lower]
        if found:
            found_categories.append(category)
            print(f"✅ {category}: Found {len(found)} keyword(s)")
            print(f"   Keywords: {', '.join(found[:5])}")
        else:
            print(f"❌ {category}: Not detected")
    
    # Overall assessment
    print(f"\n{'='*60}")
    print(f"📋 ASSESSMENT")
    print(f"{'='*60}\n")
    
    if len(text) == 0:
        print("❌ FAILED: No text extracted")
        print("💡 Solution: Check if PDF is readable, not encrypted")
    elif len(found_categories) == 0:
        print("⚠️  WARNING: Does not appear to be a medical blood test report")
        print("💡 Solution: Make sure you're uploading a blood test document")
    elif len(found_categories) < 2:
        print("⚠️  PARTIAL: Document may be incomplete or unclear")
        print("💡 Solution: Try a higher quality scan")
    else:
        print("✅ GOOD: Document appears to be a valid blood test report")
        print(f"   Detected: {', '.join(found_categories)}")
    
    # Save full text for review
    output_file = file_path + "_extracted.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"\n💾 Full extracted text saved to: {output_file}")
    print(f"\n{'='*60}")


if __name__ == "__main__":
    import os
    
    # Check if file path provided
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # Look for files in current directory
        import glob
        pdfs = glob.glob("*.pdf")
        
        if pdfs:
            print("\n📁 Found PDF files:")
            for i, pdf in enumerate(pdfs, 1):
                print(f"   {i}. {pdf}")
            
            choice = input("\nEnter file number to diagnose (or full path): ").strip()
            
            if choice.isdigit() and 1 <= int(choice) <= len(pdfs):
                file_path = pdfs[int(choice) - 1]
            else:
                file_path = choice
        else:
            file_path = input("\nEnter path to document: ").strip()
    
    # Remove quotes if present
    file_path = file_path.strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"\n❌ File not found: {file_path}")
        sys.exit(1)
    
    # Run diagnosis
    diagnose_document(file_path)
