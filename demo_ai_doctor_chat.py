"""
💬 DEMO: AI Doctor Follow-up Chat System
Interactive chat with AI doctor after patient analysis
"""

from medical_document_processor import MedicalProcessingPipeline, GEMINI_API_KEY
import os

def demo_chat_system():
    print("💬 AI DOCTOR CHAT SYSTEM DEMO")
    print("="*60)
    
    # Initialize pipeline
    pipeline = MedicalProcessingPipeline(GEMINI_API_KEY)
    
    # Check for existing patients
    patients = pipeline.db.get_all_patients()
    
    if patients.empty:
        print("📋 No patients found. Let's process a sample document first...")
        
        # Try to process a sample file
        sample_file = "sample_reports/blood_report_1_John_Smith.pdf"
        if os.path.exists(sample_file):
            print(f"📄 Processing: {sample_file}")
            patient_id = pipeline.process_single_document(sample_file, show_dashboard=False)
        else:
            print("❌ No sample data available. Please upload a medical document first.")
            return
    else:
        print(f"👥 Found {len(patients)} patients in database:")
        for _, patient in patients.iterrows():
            print(f"   ID {patient['patient_id']}: {patient['name']} ({patient['age']} years)")
        
        # Select first patient for demo
        patient_id = patients.iloc[0]['patient_id']
    
    if not patient_id:
        print("❌ No patient available for chat demo")
        return
    
    print(f"\n🎯 Starting chat demo with Patient ID: {patient_id}")
    
    # Show patient summary first (without charts)
    print("\n" + "="*60)
    print("📋 GENERATING PATIENT SUMMARY FIRST...")
    print("="*60)
    
    summary_data = pipeline.visualizer.generate_patient_summary(pipeline.db, patient_id)
    
    print("\n" + "="*60)
    print("🩺 GENERATING FOLLOW-UP RECOMMENDATIONS...")
    print("="*60)
    
    recommendations = pipeline.visualizer.generate_followup_recommendations(pipeline.db, patient_id)
    
    # Now start the interactive chat
    print("\n" + "="*60)
    print("💬 STARTING AI DOCTOR CHAT...")
    print("="*60)
    
    print("🎭 DEMO MODE: Here are some example questions you can ask:")
    print("   1. 'What additional tests should I order?'")
    print("   2. 'Is the glucose level concerning?'") 
    print("   3. 'What lifestyle changes would you recommend?'")
    print("   4. 'Should I refer to a specialist?'")
    print("   5. 'What's the risk level for this patient?'")
    print("   6. 'How often should follow-up tests be done?'")
    print("\n💡 Or ask your own questions about the patient's case!")
    
    # Start the interactive chat
    pipeline.start_followup_chat(patient_id)
    
    print("\n🎉 Chat demo completed!")
    print("\n📝 Key Features Demonstrated:")
    print("   ✅ Patient context awareness")
    print("   ✅ Conversation history tracking")
    print("   ✅ Medical expertise responses")
    print("   ✅ Typing effect for natural feel")
    print("   ✅ Conversation logging")
    print("   ✅ Professional medical guidance")

def demo_web_chat():
    print("\n" + "="*60)
    print("🌐 WEB INTERFACE CHAT DEMO")
    print("="*60)
    
    print("The AI Doctor Chat is also available in the web interface:")
    print("\n🚀 To try the web chat:")
    print("1. Run: streamlit run medical_web_app.py")
    print("2. Navigate to '👥 View Patients' page")
    print("3. Select a patient and click '📊 Generate Dashboard'")
    print("4. Scroll down to find '💬 AI Doctor Chat' section")
    print("5. Type your questions in the text area")
    print("6. Click '💬 Ask AI Doctor' to get responses")
    
    print("\n✨ Web Chat Features:")
    print("   • 💬 Real-time chat interface")
    print("   • 📜 Persistent chat history per patient")
    print("   • 🗑️ Clear chat history option")
    print("   • 💡 Built-in chat tips and examples")
    print("   • 🎯 Patient context automatically included")
    print("   • 📱 Mobile-friendly interface")
    
    print("\n🎯 Example Web Chat Questions:")
    example_questions = [
        "What additional tests should I order for this patient?",
        "Is the glucose trend concerning?", 
        "What lifestyle changes would you recommend?",
        "Should I refer to a specialist?",
        "How often should this patient have follow-up tests?",
        "What are the risk factors I should monitor?",
        "Can you explain the abnormal values?",
        "What's the prognosis for this patient?"
    ]
    
    for i, question in enumerate(example_questions, 1):
        print(f"   {i}. \"{question}\"")

if __name__ == "__main__":
    print("🏥 AI DOCTOR CHAT SYSTEM - COMPREHENSIVE DEMO")
    print("="*80)
    
    print("\n🎯 This demo shows the new follow-up chat feature:")
    print("   After generating patient summaries and recommendations,")
    print("   doctors can now chat with an AI assistant to discuss")
    print("   specific questions about the patient's case.")
    
    print("\n📋 Demo Options:")
    print("1. Command Line Chat Demo")
    print("2. Web Interface Instructions")
    print("3. Both")
    
    choice = input("\nSelect option (1/2/3): ").strip()
    
    if choice in ['1', '3']:
        demo_chat_system()
    
    if choice in ['2', '3']:
        demo_web_chat()
    
    print(f"\n🎉 AI Doctor Chat Demo Complete!")
    print("="*80)
