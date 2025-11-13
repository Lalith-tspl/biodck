"""
🩺 DEMO: Enhanced Patient Summary & Follow-up Features
Demonstrates the new comprehensive patient analysis capabilities
"""

from medical_document_processor import MedicalProcessingPipeline, GEMINI_API_KEY
import os

def main():
    print("🏥 MEDICAL DOCUMENT PROCESSOR - ENHANCED FEATURES DEMO")
    print("="*60)
    
    # Initialize pipeline
    pipeline = MedicalProcessingPipeline(GEMINI_API_KEY)
    
    # Check if we have sample data
    sample_files = [
        "sample_reports/blood_report_1_John_Smith.pdf",
        "sample_reports/blood_report_2_Sarah_Johnson.pdf"
    ]
    
    # Process sample files if they exist
    processed_patients = []
    
    for sample_file in sample_files:
        if os.path.exists(sample_file):
            print(f"\n📄 Processing: {sample_file}")
            patient_id = pipeline.process_single_document(sample_file, show_dashboard=False)
            if patient_id:
                processed_patients.append(patient_id)
        else:
            print(f"⚠️  Sample file not found: {sample_file}")
    
    # If no sample files, generate some
    if not processed_patients:
        print("\n🔧 No sample data found. Generating sample reports...")
        try:
            from generate_sample_data import generate_sample_reports
            generate_sample_reports()
            
            # Try processing again
            for sample_file in sample_files:
                if os.path.exists(sample_file):
                    patient_id = pipeline.process_single_document(sample_file, show_dashboard=False)
                    if patient_id:
                        processed_patients.append(patient_id)
        except ImportError:
            print("❌ Could not generate sample data. Please upload some medical documents first.")
            return
    
    if not processed_patients:
        print("❌ No patients available for demo. Please upload medical documents first.")
        return
    
    # Demo the enhanced features
    print("\n" + "="*80)
    print("🎯 DEMONSTRATING ENHANCED FEATURES")
    print("="*80)
    
    # Select first patient for demo
    demo_patient_id = processed_patients[0]
    
    print(f"\n🎭 DEMO PATIENT ID: {demo_patient_id}")
    
    # Show all available patients
    patients = pipeline.db.get_all_patients()
    print(f"\n👥 Available Patients ({len(patients)} total):")
    for _, patient in patients.iterrows():
        print(f"   ID {patient['patient_id']}: {patient['name']} ({patient['age']} years, {patient['gender']})")
    
    # Demo 1: Standard Dashboard (existing feature)
    print(f"\n" + "="*60)
    print("📊 FEATURE 1: STANDARD DASHBOARD (Existing)")
    print("="*60)
    
    # This will show charts + NEW summary + NEW follow-up
    pipeline.show_patient_report(demo_patient_id)
    
    # Demo 2: Standalone Patient Summary (new feature)
    print(f"\n" + "="*60)
    print("📋 FEATURE 2: COMPREHENSIVE PATIENT SUMMARY (NEW)")
    print("="*60)
    
    summary_data = pipeline.visualizer.generate_patient_summary(pipeline.db, demo_patient_id)
    
    # Demo 3: Standalone Follow-up Recommendations (new feature)
    print(f"\n" + "="*60)
    print("🩺 FEATURE 3: FOLLOW-UP RECOMMENDATIONS & CARE PLAN (NEW)")
    print("="*60)
    
    recommendations = pipeline.visualizer.generate_followup_recommendations(pipeline.db, demo_patient_id)
    
    # Demo 4: Show what data is returned (for integration)
    print(f"\n" + "="*60)
    print("💻 FEATURE 4: PROGRAMMATIC ACCESS (For Developers)")
    print("="*60)
    
    if summary_data:
        print("📋 Summary Data Structure:")
        print(f"   Patient Info: {summary_data['patient_info'][1]} (Age: {summary_data['patient_info'][2]})")
        print(f"   Risk Level: {summary_data['risk_level']}")
        print(f"   Abnormal Findings: {len(summary_data['abnormal_findings'])}")
        print(f"   Critical Findings: {len(summary_data['critical_findings'])}")
        print(f"   Risk Factors: {len(summary_data['risk_factors'])}")
    
    if recommendations:
        print(f"\n🩺 Recommendations Data Structure:")
        print(f"   Total Recommendations: {len(recommendations)}")
        
        priority_counts = {}
        for rec in recommendations:
            priority = rec['priority']
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        for priority, count in priority_counts.items():
            print(f"   {priority} Priority: {count} recommendations")
    
    # Demo 5: Web Interface Instructions
    print(f"\n" + "="*60)
    print("🌐 FEATURE 5: WEB INTERFACE INTEGRATION")
    print("="*60)
    
    print("The new features are also available in the web interface:")
    print("1. Run: streamlit run medical_web_app.py")
    print("2. Go to 'View Patients' page")
    print("3. Select a patient and click 'Generate Dashboard'")
    print("4. Scroll down to see:")
    print("   • 📋 Comprehensive Patient Summary button")
    print("   • 🩺 Follow-up Recommendations button")
    print("   • ⚠️ Quick Risk Assessment (automatic)")
    print("   • 📝 Quick Action Items (automatic)")
    print("   • 🚨 Emergency warnings")
    
    print(f"\n" + "="*80)
    print("✅ DEMO COMPLETE!")
    print("="*80)
    
    print("\n🎉 NEW FEATURES SUMMARY:")
    print("1. ✅ Comprehensive Patient Summary with risk assessment")
    print("2. ✅ AI-powered follow-up recommendations with timelines")
    print("3. ✅ Priority-based care planning (HIGH/MEDIUM/LOW)")
    print("4. ✅ Lifestyle and emergency guidance")
    print("5. ✅ Web interface integration")
    print("6. ✅ Programmatic access for developers")
    
    print("\n🚀 The medical document processing system now provides:")
    print("   • Visual charts (existing)")
    print("   • Detailed patient summaries (NEW)")
    print("   • Follow-up care plans (NEW)")
    print("   • Risk assessments (NEW)")
    print("   • Action items (NEW)")
    
    print(f"\n💡 Next steps:")
    print("   • Process more patient documents")
    print("   • Use web interface for interactive analysis")
    print("   • Integrate with existing healthcare systems")
    print("   • Customize recommendations for specific use cases")

if __name__ == "__main__":
    main()
