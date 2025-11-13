"""
FAST MODE Configuration
Edit medical_document_processor.py to use these settings for 2x faster processing
"""

# ═══════════════════════════════════════════════════════════════
# SPEED OPTIMIZATION OPTIONS
# ═══════════════════════════════════════════════════════════════

# Copy these lines and replace in medical_document_processor.py
# Around line 221-224 in DocumentProcessor.__init__()

# ──────────────────────────────────────────────────────────────
# OPTION 1: FAST MODE (15-20 seconds per document)
# ──────────────────────────────────────────────────────────────

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = False  # ← Disabled for speed
pipeline_options.images_scale = 0.8          # ← Lower quality = faster

# Trade-offs:
# ✓ 2x faster processing
# ✗ Tables not extracted as structured data
# ✗ Slightly lower OCR accuracy

# ──────────────────────────────────────────────────────────────
# OPTION 2: BALANCED MODE (30-40 seconds) - CURRENT DEFAULT
# ──────────────────────────────────────────────────────────────

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True   # ← Enabled
pipeline_options.images_scale = 1.5          # ← Medium quality

# Trade-offs:
# ✓ Good accuracy
# ✓ Extracts tables
# ✓ Reliable for medical data

# ──────────────────────────────────────────────────────────────
# OPTION 3: MAXIMUM ACCURACY (50-70 seconds)
# ──────────────────────────────────────────────────────────────

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.images_scale = 2.0          # ← High quality = slower

# Trade-offs:
# ✓ Best OCR accuracy
# ✓ Perfect for critical medical records
# ✗ Slowest processing


# ═══════════════════════════════════════════════════════════════
# HOW TO APPLY
# ═══════════════════════════════════════════════════════════════

"""
1. Open: medical_document_processor.py
2. Find: Line ~221 (in DocumentProcessor.__init__)
3. Replace the pipeline_options section with your chosen option above
4. Save the file
5. Restart Streamlit: streamlit run medical_web_app.py
"""


# ═══════════════════════════════════════════════════════════════
# BATCH PROCESSING OPTIMIZATION
# ═══════════════════════════════════════════════════════════════

"""
For processing multiple documents faster:
"""

# Instead of showing dashboard for each document:
for file in files:
    pipeline.process_single_document(file, show_dashboard=False)  # ← Skip viz

# Generate dashboards AFTER all processing:
for patient_id in range(1, len(files) + 1):
    pipeline.show_patient_report(patient_id)


# ═══════════════════════════════════════════════════════════════
# PROGRESS MONITORING
# ═══════════════════════════════════════════════════════════════

"""
Add progress tracking to see what's happening:
"""

import time

def process_with_timing(file_path):
    print(f"\n{'='*60}")
    print(f"Processing: {file_path}")
    print(f"{'='*60}")
    
    start_total = time.time()
    
    # Step 1: OCR
    start_step = time.time()
    doc_result = pipeline.doc_processor.process_document(file_path)
    print(f"⏱️  OCR took: {time.time() - start_step:.1f}s")
    
    # Step 2: AI Extraction
    start_step = time.time()
    structured_data = pipeline.ai_extractor.extract_patient_info(doc_result['text'])
    print(f"⏱️  AI took: {time.time() - start_step:.1f}s")
    
    # Step 3: Database
    start_step = time.time()
    patient_id = pipeline.db.insert_patient(...)
    print(f"⏱️  DB took: {time.time() - start_step:.1f}s")
    
    print(f"\n✅ TOTAL TIME: {time.time() - start_total:.1f}s")
    
    return patient_id


# ═══════════════════════════════════════════════════════════════
# FIRST-TIME SETUP OPTIMIZATION
# ═══════════════════════════════════════════════════════════════

"""
The FIRST run is always slower because Docling downloads AI models.
This is a ONE-TIME setup. Subsequent runs are much faster.

To pre-download models (optional):
"""

from docling.document_converter import DocumentConverter

print("Downloading models (one-time setup)...")
converter = DocumentConverter()
print("✅ Models ready! Future runs will be faster.")


# ═══════════════════════════════════════════════════════════════
# DISABLE FEATURES YOU DON'T NEED
# ═══════════════════════════════════════════════════════════════

"""
If you don't need certain features, disable them for speed:
"""

# Don't need images?
pipeline_options.generate_picture_images = False

# Don't need page images?
pipeline_options.generate_page_images = False

# Don't need OCR (if PDFs have native text)?
pipeline_options.do_ocr = False  # ← Much faster but won't work on scanned PDFs


# ═══════════════════════════════════════════════════════════════
# QUICK SPEED TEST
# ═══════════════════════════════════════════════════════════════

"""
Run this to test your current speed:
"""

def speed_test():
    from medical_document_processor import MedicalProcessingPipeline
    import time
    
    pipeline = MedicalProcessingPipeline("AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M")
    
    test_file = "sample.pdf"  # Use your test file
    
    start = time.time()
    patient_id = pipeline.process_single_document(test_file, show_dashboard=False)
    elapsed = time.time() - start
    
    print(f"\n{'='*60}")
    print(f"📊 SPEED TEST RESULTS")
    print(f"{'='*60}")
    print(f"Processing time: {elapsed:.1f} seconds")
    print(f"Per document: {elapsed:.1f}s")
    print(f"For 20 docs: ~{(elapsed * 20 / 60):.1f} minutes")
    print(f"{'='*60}")

# Run it:
# speed_test()
