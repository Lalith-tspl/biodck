"""
╔════════════════════════════════════════════════════════════╗
║   MEDICAL DOCUMENT PROCESSOR - QUICK START DEMO           ║
║   Run this to test the system with sample data            ║
╚════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from medical_document_processor import MedicalProcessingPipeline, GEMINI_API_KEY

def main():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   🏥 MEDICAL DOCUMENT PROCESSING SYSTEM                    ║
    ║   Quick Start Demo                                         ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize system
    print("\n🔧 Initializing system...")
    try:
        pipeline = MedicalProcessingPipeline(GEMINI_API_KEY, db_path="demo_medical_data.db")
        print("✅ System initialized successfully!")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    # Check for documents
    print("\n📁 Looking for documents in current directory...")
    current_dir = Path.cwd()
    
    # Find PDFs and images
    pdf_files = list(current_dir.glob("*.pdf"))
    jpg_files = list(current_dir.glob("*.jpg"))
    png_files = list(current_dir.glob("*.png"))
    jpeg_files = list(current_dir.glob("*.jpeg"))
    
    all_files = pdf_files + jpg_files + png_files + jpeg_files
    
    if not all_files:
        print("\n❌ No documents found in current directory!")
        print("\n💡 To test the system:")
        print("   1. Place some blood test reports (PDF/images) in this folder")
        print("   2. Run this script again")
        print("\n📋 Supported formats: PDF, JPG, PNG, JPEG")
        
        # Show demo usage
        print("\n" + "="*60)
        print("📖 EXAMPLE USAGE:")
        print("="*60)
        print("""
# Process single document
from medical_document_processor import MedicalProcessingPipeline

pipeline = MedicalProcessingPipeline("YOUR_API_KEY")

# Process a document
patient_id = pipeline.process_single_document('blood_report.pdf')

# View patient dashboard
pipeline.show_patient_report(patient_id)

# View all patients
pipeline.show_all_patients()

# Export data
pipeline.export_to_excel('medical_data.xlsx')
        """)
        
        return
    
    # Show found files
    print(f"\n✅ Found {len(all_files)} document(s):")
    for i, file in enumerate(all_files, 1):
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"   {i}. {file.name} ({size_mb:.2f} MB)")
    
    # Ask user what to do
    print("\n" + "="*60)
    print("🎯 CHOOSE AN OPTION:")
    print("="*60)
    print("1. Process first document only (quick demo)")
    print("2. Process all documents (full demo)")
    print("3. Exit")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    if choice == "1":
        # Process first document
        print(f"\n{'='*60}")
        print(f"🚀 Processing: {all_files[0].name}")
        print(f"{'='*60}")
        
        try:
            patient_id = pipeline.process_single_document(str(all_files[0]), show_dashboard=True)
            
            if patient_id:
                print(f"\n✅ SUCCESS! Patient ID: {patient_id}")
                print("\n📊 What you can do next:")
                print(f"   • View dashboard: pipeline.show_patient_report({patient_id})")
                print(f"   • View all patients: pipeline.show_all_patients()")
                print(f"   • Export data: pipeline.export_to_excel('data.xlsx')")
                
                # Show extracted data
                patients = pipeline.db.get_all_patients()
                print(f"\n👥 Current Database Status:")
                print(f"   Total patients: {len(patients)}")
                print(f"   Total tests: {len(pipeline.db.get_all_tests())}")
        
        except Exception as e:
            print(f"\n❌ Processing failed: {e}")
    
    elif choice == "2":
        # Process all documents
        print(f"\n{'='*60}")
        print(f"🚀 Processing {len(all_files)} documents")
        print(f"{'='*60}")
        print("\n⏳ This may take several minutes...\n")
        
        try:
            pipeline.process_multiple_documents(
                [str(f) for f in all_files],
                show_population_analysis=True
            )
            
            print("\n✅ ALL DOCUMENTS PROCESSED!")
            
            # Show summary
            patients = pipeline.db.get_all_patients()
            tests = pipeline.db.get_all_tests()
            
            print(f"\n{'='*60}")
            print("📊 DATABASE SUMMARY")
            print(f"{'='*60}")
            print(f"👥 Total Patients: {len(patients)}")
            print(f"🔬 Total Tests: {len(tests)}")
            print(f"📅 Database: demo_medical_data.db")
            
            # Export data
            export = input("\n💾 Export data to Excel? (yes/no): ").strip().lower()
            if export in ['yes', 'y']:
                output_file = "medical_export_demo.xlsx"
                pipeline.export_to_excel(output_file)
                print(f"✅ Data exported to: {output_file}")
        
        except Exception as e:
            print(f"\n❌ Processing failed: {e}")
    
    else:
        print("\n👋 Exiting...")
    
    # Cleanup
    pipeline.close()
    
    print("\n" + "="*60)
    print("🎓 NEXT STEPS:")
    print("="*60)
    print("""
1. 🌐 Try the Web Interface:
   streamlit run medical_web_app.py
   
2. 📓 Open Jupyter Notebook:
   jupyter notebook Medical_Document_Upload.ipynb
   
3. 📖 Read the documentation:
   Check README.md for full features

4. 🗄️ Query the database:
   Database file: demo_medical_data.db
   Use SQLite browser or Python pandas
    """)
    
    print("\n✅ Demo complete!")

if __name__ == "__main__":
    main()
