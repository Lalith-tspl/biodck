"""
╔════════════════════════════════════════════════════════════╗
║   MEDICAL DOCUMENT PROCESSOR - WEB INTERFACE              ║
║   Drag & Drop Upload → AI Processing → Beautiful Reports  ║
╚════════════════════════════════════════════════════════════╝

Run with: streamlit run medical_web_app.py
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

from medical_document_processor import MedicalProcessingPipeline, GEMINI_API_KEY
from dynamic_visualizer import generate_dynamic_charts, create_comparison_chart, get_available_parameters
from ai_graph_gen import AIGraphGenerator

# Page config
st.set_page_config(
    page_title="Medical Document Processor",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #E74C3C;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = None
    st.session_state.processed_files = []
    st.session_state.current_patient_id = None

# Initialize pipeline
@st.cache_resource
def init_pipeline():
    return MedicalProcessingPipeline(GEMINI_API_KEY, db_path="medical_web_data.db")

# Header
st.markdown('<div class="main-header">🏥 Medical Document Processing System</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/medical-heart.png", width=80)
    st.title("Navigation")
    
    page = st.radio(
        "Select Page:",
        ["📤 Upload Documents", "👥 View Patients", "📊 Analytics", "🤖 AI Graph Generator", "📥 Export Data"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # System status
    st.subheader("System Status")
    if st.session_state.pipeline is None:
        if st.button("🚀 Initialize System", width='stretch'):
            with st.spinner("Initializing..."):
                st.session_state.pipeline = init_pipeline()
                st.success("✅ System Ready!")
                st.rerun()
    else:
        st.success("✅ System Active")
        
        # Database stats
        pipeline = st.session_state.pipeline
        patients = pipeline.db.get_all_patients()
        tests = pipeline.db.get_all_tests()
        
        st.metric("Total Patients", len(patients))
        st.metric("Total Tests", len(tests))
        
        if st.button("🔄 Reset Database", width='stretch'):
            if st.checkbox("Confirm reset"):
                os.remove("medical_web_data.db")
                st.session_state.pipeline = None
                st.success("Database reset!")
                st.rerun()

# Main content
if st.session_state.pipeline is None:
    st.warning("⚠️ Please initialize the system using the sidebar button")
    st.stop()

pipeline = st.session_state.pipeline

# ════════════════════════════════════════════════════════════
# PAGE 1: UPLOAD DOCUMENTS
# ════════════════════════════════════════════════════════════

if page == "📤 Upload Documents":
    st.header("📤 Upload Medical Documents")
    
    st.info("💡 Supported formats: PDF, JPG, PNG, JPEG | Works with scanned documents (OCR enabled)")
    
    # Upload method selection
    upload_method = st.radio(
        "Choose upload method:",
        ["Single File", "Multiple Files (Batch)"],
        horizontal=True
    )
    
    if upload_method == "Single File":
        uploaded_file = st.file_uploader(
            "Drag and drop a medical document here",
            type=['pdf', 'jpg', 'png', 'jpeg'],
            help="Upload a blood test report or medical document"
        )
        
        if uploaded_file:
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            
            # Show file preview
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.subheader("File Details")
                st.write(f"**Name:** {uploaded_file.name}")
                st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
                st.write(f"**Type:** {uploaded_file.type}")
            
            with col2:
                if uploaded_file.type == "application/pdf":
                    st.write("📄 PDF Document")
                else:
                    st.image(uploaded_file, caption=uploaded_file.name, width='stretch')
            
            # Process button
            if st.button("🚀 Process Document", type="primary", width='stretch'):
                with st.spinner("🔄 Processing document... This may take a minute..."):
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    try:
                        # Process document
                        patient_id = pipeline.process_single_document(tmp_path, show_dashboard=False)
                        
                        if patient_id:
                            st.session_state.current_patient_id = patient_id
                            st.session_state.processed_files.append(uploaded_file.name)
                            
                            # Get extracted data
                            patient_info = pipeline.db.conn.execute(
                                "SELECT * FROM patients WHERE patient_id = ?", (patient_id,)
                            ).fetchone()
                            
                            test_info = pipeline.db.get_patient_tests(patient_id).iloc[-1]
                            
                            # Show success message
                            st.markdown('<div class="success-box">', unsafe_allow_html=True)
                            st.success(f"✅ Document processed successfully!")
                            st.markdown('</div>', unsafe_allow_html=True)
                            
                            # Show extracted data
                            st.subheader("📋 Extracted Information")
                            
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("Patient ID", patient_id)
                                st.metric("Name", patient_info[1])
                            
                            with col2:
                                st.metric("Age", patient_info[2])
                                st.metric("Gender", patient_info[3])
                            
                            with col3:
                                st.metric("Tests Recorded", len(pipeline.db.get_patient_tests(patient_id)))
                            
                            # Blood test results
                            st.subheader("🔬 Blood Test Results")
                            
                            results_col1, results_col2, results_col3 = st.columns(3)
                            
                            with results_col1:
                                if test_info['hemoglobin']:
                                    st.metric("Hemoglobin", f"{test_info['hemoglobin']:.1f} g/dL")
                                if test_info['glucose']:
                                    st.metric("Glucose", f"{test_info['glucose']:.1f} mg/dL")
                            
                            with results_col2:
                                if test_info['cholesterol']:
                                    st.metric("Cholesterol", f"{test_info['cholesterol']:.1f} mg/dL")
                                if test_info['wbc_count']:
                                    st.metric("WBC Count", f"{test_info['wbc_count']:.1f} K/μL")
                            
                            with results_col3:
                                if test_info['platelet_count']:
                                    st.metric("Platelets", f"{test_info['platelet_count']:.1f} K/μL")
                                if test_info['creatinine']:
                                    st.metric("Creatinine", f"{test_info['creatinine']:.2f} mg/dL")
                            
                            # Get all parameters for this test (dynamic parameters)
                            st.markdown("---")
                            st.subheader("📋 Complete Test Results Table")
                            
                            # Get dynamic parameters
                            params_long = pipeline.db.get_patient_parameters_long(patient_id)
                            
                            if not params_long.empty:
                                # Filter for the latest test
                                latest_test_id = test_info.name if hasattr(test_info, 'name') else test_info.get('test_id')
                                if latest_test_id:
                                    latest_params = params_long[params_long['test_id'] == latest_test_id]
                                else:
                                    latest_params = params_long
                                
                                # Create display dataframe
                                display_data = []
                                for _, row in latest_params.iterrows():
                                    result = row['value'] if pd.notna(row['value']) else row.get('value_text', 'N/A')
                                    ref_range = ''
                                    if pd.notna(row.get('ref_min')) and pd.notna(row.get('ref_max')):
                                        ref_range = f"{row['ref_min']} - {row['ref_max']}"
                                    elif pd.notna(row.get('ref_min')):
                                        ref_range = f"> {row['ref_min']}"
                                    elif pd.notna(row.get('ref_max')):
                                        ref_range = f"< {row['ref_max']}"
                                    
                                    display_data.append({
                                        'Parameter': row['parameter_name'],
                                        'Result': result,
                                        'Unit': row.get('unit', ''),
                                        'Reference Range': ref_range
                                    })
                                
                                if display_data:
                                    results_df = pd.DataFrame(display_data)
                                    st.dataframe(results_df, use_container_width=True, hide_index=True)
                            
                            # Download buttons
                            st.markdown("---")
                            st.subheader("📥 Download Options")
                            
                            dl_col1, dl_col2 = st.columns(2)
                            
                            with dl_col1:
                                # Get markdown from database
                                conn = pipeline.db.get_connection()
                                markdown_row = conn.execute(
                                    "SELECT processed_text, file_name FROM documents WHERE patient_id = ? ORDER BY uploaded_at DESC LIMIT 1",
                                    (patient_id,)
                                ).fetchone()
                                
                                if markdown_row and markdown_row[0]:
                                    markdown_filename = (markdown_row[1] or "report").rsplit('.', 1)[0] + ".md"
                                    st.download_button(
                                        "📄 Download Markdown",
                                        data=markdown_row[0],
                                        file_name=markdown_filename,
                                        mime="text/markdown",
                                        use_container_width=True
                                    )
                            
                            with dl_col2:
                                # Excel export
                                import io
                                output = io.BytesIO()
                                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                                    # Patient info
                                    patient_df = pd.DataFrame([{
                                        'Patient ID': patient_id,
                                        'Name': patient_info[1],
                                        'Age': patient_info[2],
                                        'Gender': patient_info[3]
                                    }])
                                    patient_df.to_excel(writer, sheet_name='Patient Info', index=False)
                                    
                                    # Test results
                                    if not params_long.empty:
                                        params_long.to_excel(writer, sheet_name='Test Results', index=False)
                                
                                excel_filename = f"patient_{patient_id}_results.xlsx"
                                st.download_button(
                                    "📊 Download Excel",
                                    data=output.getvalue(),
                                    file_name=excel_filename,
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    use_container_width=True
                                )
                            
                            # View dashboard button
                            st.markdown("---")
                            if st.button("📊 View Full Dashboard", width='stretch', type="primary"):
                                st.session_state.current_patient_id = patient_id
                                st.rerun()
                        
                        else:
                            st.error("❌ Failed to process document")
                    
                    finally:
                        # Clean up temp file
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
    
    else:  # Multiple Files
        uploaded_files = st.file_uploader(
            "Drag and drop multiple medical documents here",
            type=['pdf', 'jpg', 'png', 'jpeg'],
            accept_multiple_files=True,
            help="Upload multiple blood test reports"
        )
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded")
            
            # Show files
            st.subheader("Uploaded Files")
            for i, file in enumerate(uploaded_files, 1):
                st.write(f"{i}. {file.name} ({file.size / 1024:.2f} KB)")
            
            # Process button
            if st.button(f"🚀 Process All {len(uploaded_files)} Files", type="primary", width='stretch'):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                temp_files = []
                
                try:
                    # Save all files
                    for i, uploaded_file in enumerate(uploaded_files):
                        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            temp_files.append(tmp_file.name)
                    
                    # Process all files
                    success_count = 0
                    for i, tmp_path in enumerate(temp_files):
                        status_text.text(f"Processing {i+1}/{len(temp_files)}: {uploaded_files[i].name}")
                        progress_bar.progress((i + 1) / len(temp_files))
                        
                        patient_id = pipeline.process_single_document(tmp_path, show_dashboard=False)
                        
                        if patient_id:
                            success_count += 1
                            st.session_state.processed_files.append(uploaded_files[i].name)
                    
                    # Show results
                    st.success(f"✅ Successfully processed {success_count}/{len(uploaded_files)} documents!")
                    
                    # Show summary
                    all_patients = pipeline.db.get_all_patients()
                    st.dataframe(all_patients, width='stretch')
                
                finally:
                    # Clean up temp files
                    for tmp_path in temp_files:
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)

# ════════════════════════════════════════════════════════════
# PAGE 2: VIEW PATIENTS
# ════════════════════════════════════════════════════════════

elif page == "👥 View Patients":
    st.header("👥 Patient Records")
    
    patients = pipeline.db.get_all_patients()
    
    if patients.empty:
        st.warning("📭 No patients in database. Upload documents first!")
    else:
        # Search/filter
        search = st.text_input("🔍 Search patients by name", "")
        
        if search:
            patients = patients[patients['name'].str.contains(search, case=False, na=False)]
        
        # Display patients
        st.subheader(f"Total Patients: {len(patients)}")
        
        # Show as table
        st.dataframe(
            patients[['patient_id', 'name', 'age', 'gender', 'created_at']],
            width='stretch',
            hide_index=True
        )
        
        # Select patient
        st.subheader("📊 View Patient Dashboard")
        
        patient_names = {row['patient_id']: f"{row['name']} (ID: {row['patient_id']}, Age: {row['age']})" 
                        for _, row in patients.iterrows()}
        
        selected_patient_id = st.selectbox(
            "Select patient:",
            options=list(patient_names.keys()),
            format_func=lambda x: patient_names[x]
        )
        
        # Initialize session state for dashboard
        if 'show_dashboard' not in st.session_state:
            st.session_state.show_dashboard = False
        if 'current_dashboard_patient' not in st.session_state:
            st.session_state.current_dashboard_patient = None
        
        # Check if patient changed
        if st.session_state.current_dashboard_patient != selected_patient_id:
            st.session_state.show_dashboard = False
            st.session_state.current_dashboard_patient = selected_patient_id
        
        if st.button("📊 Generate Interactive Dashboard", width='stretch', type="primary"):
            st.session_state.show_dashboard = True
            st.rerun()
        
        if st.session_state.show_dashboard:
            st.subheader(f"📊 Interactive Dashboard for {patient_names[selected_patient_id]}")
            
            # Get patient tests and info
            tests = pipeline.db.get_patient_tests(selected_patient_id)
            # Dynamic parameters (new flexible store)
            params_wide = pipeline.db.get_patient_parameters_wide(selected_patient_id)
            params_long = pipeline.db.get_patient_parameters_long(selected_patient_id)
            # Auto backfill from existing fixed columns if dynamic params are not yet present
            if tests is not None and not tests.empty and (params_long is None or params_long.empty):
                pipeline.db.backfill_dynamic_params_for_patient(selected_patient_id)
                params_wide = pipeline.db.get_patient_parameters_wide(selected_patient_id)
                params_long = pipeline.db.get_patient_parameters_long(selected_patient_id)
            patient_info = pipeline.db.get_connection().execute(
                "SELECT * FROM patients WHERE patient_id = ?", (selected_patient_id,)
            ).fetchone()
            
            if tests.empty:
                st.warning("No test data available for this patient")
            else:
                # Export actions
                exp_col1, exp_col2 = st.columns([1,1])
                with exp_col1:
                    if st.button("⬇️ Export Excel", key=f"export_excel_{selected_patient_id}"):
                        import io
                        from pandas import ExcelWriter
                        output = io.BytesIO()
                        with pd.ExcelWriter(output, engine='openpyxl') as writer:
                            pipeline.db.get_all_patients().to_excel(writer, sheet_name='Patients', index=False)
                            pipeline.db.get_all_tests().to_excel(writer, sheet_name='Blood Tests', index=False)
                            if not params_long.empty:
                                params_long.to_excel(writer, sheet_name='Parameters_Long', index=False)
                                wide = params_long.pivot_table(index=['test_id','patient_id','test_date'],
                                                               columns='normalized_name', values='value', aggfunc='last').reset_index()
                                wide.columns.name = None
                                wide.to_excel(writer, sheet_name='Parameters_Wide', index=False)
                        st.download_button("Download Excel", data=output.getvalue(), file_name=f"patient_{selected_patient_id}_export.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                with exp_col2:
                    # Latest markdown from documents table
                    conn = pipeline.db.get_connection()
                    row = conn.execute("SELECT processed_text, file_name FROM documents WHERE patient_id = ? ORDER BY uploaded_at DESC LIMIT 1", (selected_patient_id,)).fetchone()
                    if row and row[0]:
                        st.download_button("⬇️ Download Latest Markdown", data=row[0], file_name=(row[1] or "report").rsplit('.',1)[0] + ".md", mime="text/markdown")

                # Create tabs for different views
                tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "📈 Performance Trends", "📋 Detailed Analysis", "📑 Document Structure", "💬 AI Chat"])
                
                # ============ TAB 1: OVERVIEW ============
                with tab1:
                    st.markdown("### 📊 Patient Overview")
                    
                    # Helper function to safely get numeric values
                    def safe_get_value(row, key, default=0):
                        val = row.get(key, default)
                        return val if val is not None and not pd.isna(val) else default
                    
                    # Key metrics in columns
                    col1, col2, col3, col4 = st.columns(4)
                    
                    latest = tests.iloc[-1]
                    
                    with col1:
                        hb_val = safe_get_value(latest, 'hemoglobin', 0)
                        hb_status = "🟢 Normal" if hb_val > 0 and 12 <= hb_val <= 16 else "🔴 Abnormal" if hb_val > 0 else "N/A"
                        st.metric("Hemoglobin", f"{hb_val:.1f} g/dL" if hb_val else "N/A", 
                                 delta=hb_status, delta_color="normal" if "Normal" in hb_status else "inverse")
                    
                    with col2:
                        gluc_val = safe_get_value(latest, 'glucose', 0)
                        gluc_status = "🟢 Normal" if gluc_val > 0 and gluc_val < 100 else ("🟡 Pre-diabetes" if 0 < gluc_val < 126 else ("🔴 High" if gluc_val > 0 else "N/A"))
                        st.metric("Glucose", f"{gluc_val:.1f} mg/dL" if gluc_val else "N/A",
                                 delta=gluc_status, delta_color="normal" if "Normal" in gluc_status else "inverse")
                    
                    with col3:
                        chol_val = safe_get_value(latest, 'cholesterol', 0)
                        chol_status = "🟢 Normal" if chol_val > 0 and chol_val < 200 else ("🔴 High" if chol_val > 0 else "N/A")
                        st.metric("Cholesterol", f"{chol_val:.1f} mg/dL" if chol_val else "N/A",
                                 delta=chol_status, delta_color="normal" if "Normal" in chol_status else "inverse")
                    
                    with col4:
                        st.metric("Total Tests", len(tests))
                    
                    st.markdown("---")
                    
                    # Interactive donut chart for test distribution
                    col_left, col_right = st.columns([1, 1])
                    
                    with col_left:
                        st.markdown("#### 🩸 Blood Parameter Status")
                        
                        # Create status summary
                        status_data = []
                        if hb_val > 0: 
                            status_data.append({"Parameter": "Hemoglobin", "Status": "Normal" if 12 <= hb_val <= 16 else "Abnormal", "Value": hb_val})
                        if gluc_val > 0: 
                            status_data.append({"Parameter": "Glucose", "Status": "Normal" if gluc_val < 100 else "Abnormal", "Value": gluc_val})
                        if chol_val > 0: 
                            status_data.append({"Parameter": "Cholesterol", "Status": "Normal" if chol_val < 200 else "Abnormal", "Value": chol_val})
                        
                        if status_data:
                            status_df = pd.DataFrame(status_data)
                            status_counts = status_df['Status'].value_counts()
                            
                            fig_donut = go.Figure(data=[go.Pie(
                                labels=status_counts.index,
                                values=status_counts.values,
                                hole=0.5,
                                marker=dict(colors=['#2ecc71', '#e74c3c']),
                                textinfo='label+percent',
                                textfont=dict(size=14)
                            )])
                            fig_donut.update_layout(
                                title="Parameter Status Distribution",
                                height=300,
                                showlegend=True,
                                margin=dict(t=40, b=0, l=0, r=0)
                            )
                            st.plotly_chart(fig_donut, use_container_width=True)
                    
                    with col_right:
                        st.markdown("#### 📅 Test History Timeline")
                        
                        # Timeline of tests
                        tests_timeline = tests[['test_date']].copy()
                        tests_timeline['count'] = 1
                        tests_timeline['test_date'] = pd.to_datetime(tests_timeline['test_date'])
                        
                        fig_timeline = go.Figure()
                        fig_timeline.add_trace(go.Scatter(
                            x=tests_timeline['test_date'],
                            y=tests_timeline['count'].cumsum(),
                            mode='lines+markers',
                            name='Cumulative Tests',
                            line=dict(color='#3498db', width=3),
                            marker=dict(size=10)
                        ))
                        fig_timeline.update_layout(
                            title="Cumulative Tests Over Time",
                            xaxis_title="Date",
                            yaxis_title="Number of Tests",
                            height=300,
                            hovermode='x unified',
                            margin=dict(t=40, b=40, l=40, r=40)
                        )
                        st.plotly_chart(fig_timeline, use_container_width=True)
                
                # ============ TAB 2: PERFORMANCE TRENDS (DYNAMIC) ============
                with tab2:
                    st.markdown("### 📈 Dynamic Blood Parameter Trends")
                    st.info("💡 **Smart Visualization**: Charts are automatically generated based on your uploaded test results!")
                    
                    # Use dynamic parameter pivot if available; else fallback to fixed tests
                    trends_df = params_wide if not params_wide.empty else tests
                    # Get available parameters
                    available_params = get_available_parameters(trends_df)
                    
                    if available_params:
                        st.success(f"✅ Found {len(available_params)} parameters: {', '.join([p.upper() for p in available_params[:8]])}{' and more...' if len(available_params) > 8 else ''}")
                        
                        # Generate dynamic charts grouped by category
                        dynamic_figures = generate_dynamic_charts(trends_df)
                        
                        # Display each category
                        for category, fig in dynamic_figures.items():
                            st.markdown(f"#### {category}")
                            st.plotly_chart(fig, use_container_width=True)
                            st.markdown("---")
                        
                        # Special: Kidney Function Comparison (if both urea and BUN exist)
                        if 'urea' in available_params and 'bun' in available_params:
                            st.markdown("#### 🔬 Special Analysis: Urea vs BUN Comparison")
                            comparison_fig = create_comparison_chart(trends_df, 'urea', 'bun')
                            st.plotly_chart(comparison_fig, use_container_width=True)
                    
                    else:
                        st.warning("No numeric parameters found in test data")
                    
                    # Keep the original static charts as fallback
                    with st.expander("📊 View Standard Charts (Hemoglobin, Glucose, Cholesterol, WBC)"):
                        fig_trends = make_subplots(
                            rows=2, cols=2,
                            subplot_titles=('Hemoglobin Trend', 'Glucose Trend', 'Cholesterol Trend', 'WBC Count Trend'),
                            vertical_spacing=0.12,
                            horizontal_spacing=0.1
                        )
                    
                    # Hemoglobin
                    if 'hemoglobin' in tests.columns:
                        hb_data = tests[['test_date', 'hemoglobin']].dropna()
                        if not hb_data.empty:
                            fig_trends.add_trace(
                                go.Scatter(x=hb_data['test_date'], y=hb_data['hemoglobin'],
                                          mode='lines+markers', name='Hemoglobin',
                                          line=dict(color='#e74c3c', width=3),
                                          marker=dict(size=10),
                                          hovertemplate='<b>Date</b>: %{x}<br><b>Hb</b>: %{y:.1f} g/dL'),
                                row=1, col=1
                            )
                            fig_trends.add_hline(y=13.5, line_dash="dash", line_color="green", 
                                               annotation_text="Normal", row=1, col=1)
                    
                    # Glucose
                    if 'glucose' in tests.columns:
                        gluc_data = tests[['test_date', 'glucose']].dropna()
                        if not gluc_data.empty:
                            fig_trends.add_trace(
                                go.Scatter(x=gluc_data['test_date'], y=gluc_data['glucose'],
                                          mode='lines+markers', name='Glucose',
                                          line=dict(color='#9b59b6', width=3),
                                          marker=dict(size=10),
                                          hovertemplate='<b>Date</b>: %{x}<br><b>Glucose</b>: %{y:.1f} mg/dL'),
                                row=1, col=2
                            )
                            fig_trends.add_hline(y=100, line_dash="dash", line_color="orange",
                                               annotation_text="Pre-diabetes threshold", row=1, col=2)
                    
                    # Cholesterol
                    if 'cholesterol' in tests.columns:
                        chol_data = tests[['test_date', 'cholesterol']].dropna()
                        if not chol_data.empty:
                            fig_trends.add_trace(
                                go.Scatter(x=chol_data['test_date'], y=chol_data['cholesterol'],
                                          mode='lines+markers', name='Cholesterol',
                                          line=dict(color='#1abc9c', width=3),
                                          marker=dict(size=10),
                                          hovertemplate='<b>Date</b>: %{x}<br><b>Chol</b>: %{y:.1f} mg/dL'),
                                row=2, col=1
                            )
                            fig_trends.add_hline(y=200, line_dash="dash", line_color="red",
                                               annotation_text="High risk", row=2, col=1)
                    
                    # WBC Count
                    if 'wbc_count' in tests.columns:
                        wbc_data = tests[['test_date', 'wbc_count']].dropna()
                        if not wbc_data.empty:
                            fig_trends.add_trace(
                                go.Scatter(x=wbc_data['test_date'], y=wbc_data['wbc_count'],
                                          mode='lines+markers', name='WBC',
                                          line=dict(color='#f39c12', width=3),
                                          marker=dict(size=10),
                                          hovertemplate='<b>Date</b>: %{x}<br><b>WBC</b>: %{y:.1f} K/μL'),
                                row=2, col=2
                            )
                    
                    fig_trends.update_layout(
                        height=600,
                        showlegend=False,
                        hovermode='closest',
                        title_text="Interactive Blood Parameter Trends (Hover for details)"
                    )
                    fig_trends.update_xaxes(title_text="Date")
                    fig_trends.update_yaxes(title_text="Value")
                    
                    st.plotly_chart(fig_trends, use_container_width=True)
                    
                    # Trend analysis summary
                    st.markdown("#### 📊 Trend Analysis")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if len(tests) > 1:
                            # Calculate changes
                            first_test = tests.iloc[0]
                            last_test = tests.iloc[-1]
                            
                            changes = []
                            for param in ['hemoglobin', 'glucose', 'cholesterol', 'wbc_count']:
                                if param in tests.columns:
                                    first_val = first_test.get(param)
                                    last_val = last_test.get(param)
                                    if first_val and last_val and first_val != 0:
                                        change_pct = ((last_val - first_val) / first_val) * 100
                                        changes.append({
                                            'Parameter': param.replace('_', ' ').title(),
                                            'First': f"{first_val:.1f}",
                                            'Latest': f"{last_val:.1f}",
                                            'Change %': f"{change_pct:+.1f}%",
                                            'Trend': '📈' if change_pct > 0 else '📉'
                                        })
                            
                            if changes:
                                changes_df = pd.DataFrame(changes)
                                st.dataframe(changes_df, use_container_width=True, hide_index=True)
                    
                    with col2:
                        st.info("""
                        **💡 How to use this chart:**
                        - 🖱️ **Hover** over points to see exact values
                        - 🔍 **Zoom** by clicking and dragging
                        - 📷 **Download** using the camera icon
                        - 🔄 **Reset** with the home icon
                        - Dashed lines show **reference ranges**
                        """)
                
                # ============ TAB 3: DETAILED ANALYSIS ============
                with tab3:
                    st.markdown("### 📋 Detailed Test Results (Dynamic)")
                    
                    if not params_long.empty:
                        # Show long-form with units and reference ranges (include text values)
                        df_show = params_long.copy()
                        # Compose a single 'result' column preferring numeric value, else text
                        def compose_result(row):
                            v = row.get('value')
                            if pd.notna(v):
                                return v
                            vt = row.get('value_text')
                            return vt if vt is not None else ''
                        df_show['result'] = df_show.apply(compose_result, axis=1)
                        df_show = df_show[['test_date','parameter_name','result','unit','ref_min','ref_max']]
                        st.dataframe(df_show, use_container_width=True, height=380)
                        
                        # Heatmap from wide table
                        st.markdown("#### 🔥 Parameter Heatmap")
                        if not params_wide.empty:
                            numeric_cols = [c for c in params_wide.columns if c not in ['test_id','test_date']]
                            if len(numeric_cols) > 0:
                                heatmap_data = params_wide[numeric_cols].fillna(0)
                                fig_heatmap = go.Figure(data=go.Heatmap(
                                    z=heatmap_data.T.values,
                                    x=params_wide['test_date'],
                                    y=numeric_cols,
                                    colorscale='RdYlGn_r',
                                    hovertemplate='<b>Date</b>: %{x}<br><b>Parameter</b>: %{y}<br><b>Value</b>: %{z:.2f}<extra></extra>'
                                ))
                                fig_heatmap.update_layout(
                                    title="Blood Parameter Heatmap (Darker = Higher values)",
                                    xaxis_title="Test Date",
                                    yaxis_title="Parameter",
                                    height=420
                                )
                                st.plotly_chart(fig_heatmap, use_container_width=True)
                    else:
                        st.info("No dynamic parameters saved yet for this patient. Process a report to populate.")
                
                # ============ TAB 4: DOCUMENT STRUCTURE ============
                with tab4:
                    st.markdown("### 📑 Document Structure & Navigation")
                    st.info("Browse the hierarchical structure of medical documents")
                    
                    # Get documents for this patient
                    conn = pipeline.db.get_connection()
                    docs = conn.execute(
                        "SELECT doc_id, file_name, uploaded_at FROM documents WHERE patient_id = ? ORDER BY uploaded_at DESC",
                        (selected_patient_id,)
                    ).fetchall()
                    
                    if docs:
                        # Document selector
                        doc_options = {f"{doc[1]} ({doc[2]})": doc[0] for doc in docs}
                        selected_doc_label = st.selectbox("📄 Select Document", list(doc_options.keys()))
                        selected_doc_id = doc_options[selected_doc_label]
                        
                        # Get sections for selected document
                        sections_df = pipeline.db.get_document_sections(selected_doc_id)
                        
                        if not sections_df.empty:
                            st.markdown(f"**Found {len(sections_df)} sections in document**")
                            
                            # Display options
                            view_mode = st.radio("View Mode", ["Tree View", "Flat List", "By Type"], horizontal=True)
                            
                            if view_mode == "Tree View":
                                # Hierarchical tree view
                                st.markdown("#### 🌳 Hierarchical Structure")
                                hierarchy = pipeline.db.get_section_hierarchy(selected_doc_id)
                                
                                def render_section_tree(sections, level=0):
                                    for section in sections:
                                        indent = "  " * level
                                        icon = "📄" if section['section_type'] == 'text' else "📋" if 'table' in section['section_type'].lower() else "📌"
                                        title = section['section_title'] or f"{section['section_type']}"
                                        
                                        with st.expander(f"{indent}{icon} {title} (Level {section['section_level']})", expanded=(level < 2)):
                                            col1, col2 = st.columns([1, 3])
                                            with col1:
                                                st.markdown(f"**Type:** {section['section_type']}")
                                                if section['page_number']:
                                                    st.markdown(f"**Page:** {section['page_number']}")
                                            with col2:
                                                content = section['content_text']
                                                if content:
                                                    st.text_area("Content", content[:500] + ("..." if len(content) > 500 else ""), 
                                                               height=100, key=f"section_{section['section_id']}")
                                        
                                        # Render children
                                        if section.get('children'):
                                            render_section_tree(section['children'], level + 1)
                                
                                render_section_tree(hierarchy)
                            
                            elif view_mode == "Flat List":
                                # Simple list view
                                st.markdown("#### 📋 All Sections")
                                for idx, row in sections_df.iterrows():
                                    with st.expander(f"{row['section_type']}: {row['section_title'] or 'Untitled'} (Order: {row['section_order']})"):
                                        col1, col2, col3 = st.columns(3)
                                        with col1:
                                            st.markdown(f"**Level:** {row['section_level']}")
                                        with col2:
                                            st.markdown(f"**Type:** {row['section_type']}")
                                        with col3:
                                            if row['page_number']:
                                                st.markdown(f"**Page:** {row['page_number']}")
                                        
                                        if row['content_text']:
                                            st.text_area("Content", row['content_text'][:500] + ("..." if len(row['content_text']) > 500 else ""),
                                                       height=100, key=f"flat_{row['section_id']}")
                            
                            else:  # By Type
                                # Group by section type
                                st.markdown("#### 🏷️ Sections by Type")
                                section_types = sections_df['section_type'].unique()
                                
                                for stype in section_types:
                                    type_sections = sections_df[sections_df['section_type'] == stype]
                                    with st.expander(f"{stype} ({len(type_sections)} sections)"):
                                        for idx, row in type_sections.iterrows():
                                            st.markdown(f"**{row['section_title'] or 'Untitled'}** (Level {row['section_level']}, Page {row['page_number'] or 'N/A'})")
                                            if row['content_text']:
                                                st.caption(row['content_text'][:200] + ("..." if len(row['content_text']) > 200 else ""))
                                            st.markdown("---")
                        else:
                            st.warning("⚠️ No document structure found. This document may have been processed before structure extraction was enabled.")
                            st.info("💡 Reprocess the document to extract its structure.")
                    else:
                        st.info("No documents found for this patient. Upload a document to see its structure.")
                
                # ============ TAB 5: AI CHAT ============
                with tab5:
                    st.markdown("### 💬 AI Doctor Consultation")
                    
                    # Patient Summary Section
                    st.subheader("📋 Comprehensive Patient Summary")
                    
                    if st.button("📋 Generate Patient Summary", width='stretch'):
                        with st.spinner("Generating comprehensive summary..."):
                            summary_data = pipeline.visualizer.generate_patient_summary(pipeline.db, selected_patient_id)
                            st.success("✅ Patient summary generated! Check console for detailed output.")
                    
                    # Follow-up Recommendations Section  
                    st.subheader("🩺 Follow-up Recommendations")
                    
                    if st.button("🩺 Generate Follow-up Plan", width='stretch'):
                        with st.spinner("Generating follow-up recommendations..."):
                            recommendations = pipeline.visualizer.generate_followup_recommendations(pipeline.db, selected_patient_id)
                            st.success("✅ Follow-up recommendations generated! Check console for detailed care plan.")
                    
                    # AI Doctor Chat Section
                    st.markdown("---")
                    st.subheader("💬 AI Doctor Chat")
                    st.info("💡 **New Feature**: Chat with AI Doctor about this patient's case!")
                    
                    # Initialize chat session state
                    if f'chat_history_{selected_patient_id}' not in st.session_state:
                        st.session_state[f'chat_history_{selected_patient_id}'] = []
                    
                    # Get patient context for chat
                    patient_info = pipeline.db.get_connection().execute(
                        "SELECT * FROM patients WHERE patient_id = ?", (selected_patient_id,)
                    ).fetchone()
                    
                    latest = tests.iloc[-1]
                    patient_context = f"""
PATIENT: {patient_info[1]} ({patient_info[2]} years, {patient_info[3]})
LATEST RESULTS: Hb:{latest.get('hemoglobin', 'N/A')}, Glucose:{latest.get('glucose', 'N/A')}, Chol:{latest.get('cholesterol', 'N/A')}
TOTAL TESTS: {len(tests)}
"""
                    
                    # Chat interface
                    with st.container():
                        # Chat input form at the top
                        with st.form(f"chat_form_{selected_patient_id}", clear_on_submit=True):
                            doctor_question = st.text_area(
                                "💬 Ask AI Doctor about this patient:",
                                placeholder="e.g., What additional tests should I order? Is the glucose trend concerning?",
                                height=100,
                                key=f"chat_input_{selected_patient_id}"
                            )
                            
                            col1, col2, col3 = st.columns([2, 2, 3])
                            with col1:
                                submit_chat = st.form_submit_button("💬 Ask AI Doctor", type="primary")
                            with col2:
                                clear_chat = st.form_submit_button("🗑️ Clear Chat")
                        
                        # Handle clear chat
                        if clear_chat:
                            st.session_state[f'chat_history_{selected_patient_id}'] = []
                            st.success("✅ Chat history cleared!")
                            st.rerun()
                        
                        # Process new question
                        if submit_chat and doctor_question.strip():
                            # Add doctor question to history
                            st.session_state[f'chat_history_{selected_patient_id}'].append({
                                'role': 'doctor',
                                'content': doctor_question
                            })
                            
                            # Generate AI response
                            with st.spinner("🤖 AI Doctor is thinking..."):
                                try:
                                    # Create chat prompt
                                    chat_history = st.session_state[f'chat_history_{selected_patient_id}']
                                    conversation_context = "\n".join([
                                        f"{'Doctor' if msg['role'] == 'doctor' else 'AI Doctor'}: {msg['content']}"
                                        for msg in chat_history[-10:]  # Last 10 messages
                                    ])
                                    
                                    chat_prompt = f"""
You are an AI medical assistant helping a doctor analyze a patient's case. 
Provide professional, helpful insights while being conversational.

{patient_context}

CONVERSATION HISTORY:
{conversation_context}

DOCTOR'S CURRENT QUESTION: {doctor_question}

Provide a helpful response as an AI medical assistant:
- Be specific about the patient's data when relevant
- Suggest additional tests or follow-up if appropriate
- Mention concerning patterns or trends
- Keep responses concise but informative
- Remind that this is AI assistance and clinical judgment is important

Response:"""
                                    
                                    # Get AI response
                                    response = pipeline.ai_extractor.model.generate_content(chat_prompt)
                                    ai_response = response.text.strip()
                                    
                                    # Add AI response to history
                                    st.session_state[f'chat_history_{selected_patient_id}'].append({
                                        'role': 'ai',
                                        'content': ai_response
                                    })
                                    
                                except Exception as e:
                                    st.error(f"❌ Error getting AI response: {str(e)}")
                                    # Remove the question from history if AI failed
                                    if st.session_state[f'chat_history_{selected_patient_id}']:
                                        st.session_state[f'chat_history_{selected_patient_id}'].pop()
                    
                        # Display chat history AFTER processing
                        st.markdown("---")
                        if st.session_state[f'chat_history_{selected_patient_id}']:
                            st.subheader("💬 Conversation History")
                            
                            # Create a scrollable chat container
                            chat_container = st.container()
                            with chat_container:
                                for i, message in enumerate(st.session_state[f'chat_history_{selected_patient_id}']):
                                    if message['role'] == 'doctor':
                                        st.info(f"**👨‍⚕️ Dr. Question:**\n\n{message['content']}")
                                    else:
                                        st.success(f"**🤖 AI Doctor:**\n\n{message['content']}")
                        else:
                            st.info("💡 No conversation yet. Ask a question above to start chatting with AI Doctor!")
                    
                    # Chat tips
                    with st.expander("💡 Chat Tips"):
                        st.markdown("""
                        **Good questions to ask:**
                        - "What additional tests should I order for this patient?"
                        - "Is the glucose trend concerning?"
                        - "What lifestyle changes would you recommend?"
                        - "Should I refer to a specialist?"
                        - "How often should this patient have follow-up tests?"
                        - "What are the risk factors I should monitor?"
                        
                        **Note**: This AI assistant provides suggestions based on the patient's data. 
                        Always use your clinical judgment for final decisions.
                        """)
                
                # Quick Risk Assessment Display
                st.markdown("---")
                st.subheader("⚠️ Quick Risk Assessment")
                
                latest = tests.iloc[-1]
                risk_factors = []
                
                # Helper to safely get numeric values
                def safe_get(key, default=0):
                    val = latest.get(key, default)
                    return val if val is not None else default
                
                # Check for abnormal values
                glucose = safe_get('glucose')
                if glucose > 126:
                    risk_factors.append("🔴 High glucose - Diabetes risk")
                elif glucose > 100:
                    risk_factors.append("🟡 Borderline glucose - Pre-diabetes")
                
                cholesterol = safe_get('cholesterol')
                if cholesterol > 240:
                    risk_factors.append("🔴 High cholesterol - Cardiovascular risk")
                elif cholesterol > 200:
                    risk_factors.append("🟡 Elevated cholesterol")
                
                hemoglobin = safe_get('hemoglobin')
                if hemoglobin > 0 and hemoglobin < 12:
                    risk_factors.append("🔴 Low hemoglobin - Anemia risk")
                
                creatinine = safe_get('creatinine')
                if creatinine > 1.3:
                    risk_factors.append("🔴 High creatinine - Kidney function concern")
                
                if risk_factors:
                    st.warning("Risk factors identified:")
                    for factor in risk_factors:
                        st.write(f"• {factor}")
                else:
                    st.success("🟢 No significant risk factors identified in latest test")
                
                # Quick Action Items
                st.markdown("---")
                st.subheader("📝 Quick Action Items")
                
                action_items = []
                
                # Generate quick recommendations
                if glucose > 100:
                    action_items.append("Schedule HbA1c test")
                if cholesterol > 200:
                    action_items.append("Lipid panel and cardiac assessment")
                if hemoglobin > 0 and hemoglobin < 12:
                    action_items.append("Iron studies and B12/folate levels")
                
                # Age-based recommendations
                patient_info = pipeline.db.get_connection().execute(
                    "SELECT age FROM patients WHERE patient_id = ?", (selected_patient_id,)
                ).fetchone()
                
                if patient_info and patient_info[0] > 50:
                    action_items.append("Age-appropriate cancer screening")
                
                if not action_items:
                    action_items.append("Continue routine monitoring")
                    action_items.append("Maintain healthy lifestyle")
                
                for i, item in enumerate(action_items, 1):
                    st.write(f"{i}. {item}")
                
                # Emergency Contact Info
                st.markdown("---")
                st.error("🚨 **Emergency**: If experiencing chest pain, severe symptoms, or concerning changes, seek immediate medical attention!")
                
                st.info("💡 **Note**: This automated analysis is for informational purposes only. Always consult with healthcare professionals for medical decisions.")

# ════════════════════════════════════════════════════════════
# PAGE 3: ANALYTICS
# ════════════════════════════════════════════════════════════

elif page == "📊 Analytics":
    st.header("📊 Population Analytics")
    
    patients = pipeline.db.get_all_patients()
    
    if patients.empty:
        st.warning("📭 No data available. Upload documents first!")
    else:
        # Get all dynamic parameters from all patients
        all_params_df = pd.DataFrame()
        for _, patient in patients.iterrows():
            patient_params = pipeline.db.get_patient_parameters(patient['patient_id'])
            if not patient_params.empty:
                all_params_df = pd.concat([all_params_df, patient_params], ignore_index=True)
        
        if all_params_df.empty:
            st.warning("📭 No test parameters found. Upload and process documents first!")
        else:
            # Summary metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Patients", len(patients))
            with col2:
                unique_tests = all_params_df['test_id'].nunique()
                st.metric("Total Tests", unique_tests)
            with col3:
                avg_age = patients['age'].mean()
                st.metric("Average Age", f"{avg_age:.1f} years")
            with col4:
                male_count = len(patients[patients['gender'] == 'M'])
                st.metric("Male/Female", f"{male_count}/{len(patients) - male_count}")
        
            # Visualizations - DYNAMIC based on extracted parameters
            st.subheader("📈 Data Distributions")
            
            # Show parameter categories
            st.write("**Available Parameter Categories:**")
            categories = all_params_df['category'].value_counts()
            col1, col2, col3 = st.columns(3)
            for idx, (cat, count) in enumerate(categories.items()):
                if idx % 3 == 0:
                    col1.metric(cat if cat else "Uncategorized", count)
                elif idx % 3 == 1:
                    col2.metric(cat if cat else "Uncategorized", count)
                else:
                    col3.metric(cat if cat else "Uncategorized", count)
            
            st.markdown("---")
            
            # Top parameters by frequency
            st.subheader("📊 Most Common Parameters")
            top_params = all_params_df['parameter_name'].value_counts().head(10)
            
            fig_params = go.Figure(data=[
                go.Bar(
                    x=top_params.values,
                    y=top_params.index,
                    orientation='h',
                    marker=dict(color='#3498db')
                )
            ])
            fig_params.update_layout(
                title="Top 10 Most Frequently Measured Parameters",
                xaxis_title="Number of Measurements",
                yaxis_title="Parameter",
                height=400
            )
            st.plotly_chart(fig_params, use_container_width=True)
            
            # Parameter value distributions
            st.subheader("📈 Parameter Value Distributions")
            
            # Let user select parameters to visualize
            available_params = all_params_df['normalized_name'].unique()
            selected_params = st.multiselect(
                "Select parameters to visualize:",
                options=available_params,
                default=list(available_params[:min(4, len(available_params))])
            )
            
            if selected_params:
                cols = min(2, len(selected_params))
                rows = (len(selected_params) + cols - 1) // cols
                
                fig = make_subplots(
                    rows=rows, cols=cols,
                    subplot_titles=[p.replace('_', ' ').title() for p in selected_params]
                )
                
                for idx, param in enumerate(selected_params):
                    row = (idx // cols) + 1
                    col = (idx % cols) + 1
                    
                    param_data = all_params_df[all_params_df['normalized_name'] == param]['value'].dropna()
                    
                    if not param_data.empty:
                        fig.add_trace(
                            go.Histogram(
                                x=param_data,
                                name=param.replace('_', ' ').title(),
                                marker_color='#3498db',
                                showlegend=False
                            ),
                            row=row, col=col
                        )
                
                fig.update_layout(height=300*rows, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            # Age and Gender distribution
            st.subheader("👥 Patient Demographics")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig_age = go.Figure(data=[
                    go.Histogram(
                        x=patients['age'],
                        marker_color='#3498db',
                        nbinsx=15
                    )
                ])
                fig_age.update_layout(
                    title="Age Distribution",
                    xaxis_title="Age (years)",
                    yaxis_title="Count",
                    height=300
                )
                st.plotly_chart(fig_age, use_container_width=True)
            
            with col2:
                gender_counts = patients['gender'].value_counts()
                fig_gender = go.Figure(data=[
                    go.Pie(
                        labels=gender_counts.index,
                        values=gender_counts.values,
                        marker=dict(colors=['#e74c3c', '#3498db'])
                    )
                ])
                fig_gender.update_layout(
                    title="Gender Distribution",
                    height=300
                )
                st.plotly_chart(fig_gender, use_container_width=True)

# ════════════════════════════════════════════════════════════
# PAGE 4: AI GRAPH GENERATOR
# ════════════════════════════════════════════════════════════

elif page == "🤖 AI Graph Generator":
    st.header("🤖 AI-Powered Graph Generator")
    
    st.info("💡 Use AI to generate custom visualizations based on your medical data")
    
    patients = pipeline.db.get_all_patients()
    
    if patients.empty:
        st.warning("📭 No patient data available. Please upload documents first.")
    else:
        # Patient selection
        st.subheader("Select Patient")
        
        patient_names = [f"{p['name']} (Age: {p['age']}, Gender: {p['gender']})" 
                        for _, p in patients.iterrows()]
        
        selected_idx = st.selectbox(
            "Choose a patient:",
            range(len(patient_names)),
            format_func=lambda x: patient_names[x]
        )
        
        selected_patient = patients.iloc[selected_idx]
        patient_id = selected_patient['patient_id']
        
        # Get patient's test data
        tests = pipeline.db.get_all_tests()
        patient_tests = tests[tests['patient_id'] == patient_id]
        
        if patient_tests.empty:
            st.warning(f"No test data found for {selected_patient['name']}")
        else:
            # Display patient info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Name", selected_patient['name'])
            with col2:
                st.metric("Age", selected_patient['age'])
            with col3:
                st.metric("Gender", selected_patient['gender'])
            
            st.markdown("---")
            
            # Get parameters
            parameters = pipeline.db.get_patient_parameters(patient_id)
            
            if parameters.empty:
                st.warning("No parameters found for this patient")
            else:
                st.subheader(f"📊 Available Parameters ({len(parameters)} found)")
                
                # Show parameters in expandable section
                with st.expander("View All Parameters"):
                    st.dataframe(parameters[['parameter_name', 'value', 'unit', 'category']], 
                               use_container_width=True)
                
                st.markdown("---")
                
                # Initialize AI Graph Generator
                if 'ai_graph_gen' not in st.session_state:
                    st.session_state.ai_graph_gen = AIGraphGenerator(GEMINI_API_KEY)
                
                ai_gen = st.session_state.ai_graph_gen
                
                # Generate button
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.subheader("🎨 Generate Custom Visualization")
                    st.write("AI will analyze the parameters and create an appropriate visualization")
                
                with col2:
                    generate_btn = st.button("🚀 Generate Graph", type="primary", use_container_width=True)
                
                if generate_btn:
                    with st.spinner("🤖 AI is analyzing data and generating visualization code..."):
                        try:
                            # Prepare data
                            params_list = parameters.to_dict('records')
                            patient_info = {
                                'name': selected_patient['name'],
                                'age': int(selected_patient['age']),
                                'gender': selected_patient['gender']
                            }
                            
                            # Generate visualization code
                            viz_code = ai_gen.generate_visualization_code(params_list, patient_info)
                            
                            if viz_code:
                                st.success("✅ Visualization code generated!")
                                
                                # Show generated code
                                with st.expander("📝 View Generated Code"):
                                    st.code(viz_code, language='python')
                                
                                # Execute and display
                                st.subheader("📊 Generated Visualization")
                                
                                try:
                                    fig = ai_gen.execute_generated_code(viz_code, params_list, patient_info)
                                    
                                    if fig:
                                        st.plotly_chart(fig, use_container_width=True)
                                        
                                        # Download button
                                        st.download_button(
                                            label="💾 Download Visualization Code",
                                            data=viz_code,
                                            file_name=f"visualization_{patient_id}.py",
                                            mime="text/plain"
                                        )
                                    else:
                                        st.error("❌ Failed to generate visualization")
                                        
                                except Exception as exec_err:
                                    st.error(f"❌ Error executing visualization: {exec_err}")
                                    st.code(str(exec_err))
                            else:
                                st.error("❌ Failed to generate visualization code")
                                
                        except Exception as e:
                            st.error(f"❌ Error: {e}")
                            st.exception(e)
                
                # Show example
                st.markdown("---")
                st.subheader("💡 How it works")
                st.write("""
                1. **AI Analysis**: Gemini AI analyzes your medical parameters
                2. **Smart Grouping**: Parameters are grouped by medical category
                3. **Custom Code**: AI generates Python code for visualization
                4. **Execution**: Code is executed to create interactive charts
                5. **Download**: You can download the code for reuse
                """)

# ════════════════════════════════════════════════════════════
# PAGE 5: EXPORT DATA
# ════════════════════════════════════════════════════════════

elif page == "📥 Export Data":
    st.header("📥 Export Data")
    
    patients = pipeline.db.get_all_patients()
    tests = pipeline.db.get_all_tests()
    
    if tests.empty:
        st.warning("📭 No data available to export")
    else:
        st.subheader("Available Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Patients", len(patients))
            st.metric("Tests", len(tests))
        
        with col2:
            st.write("**Data includes:**")
            st.write("- Patient information")
            st.write("- Blood test results")
            st.write("- Document metadata")
        
        # Export format
        st.subheader("Export Options")
        
        export_format = st.radio(
            "Select format:",
            ["Excel (.xlsx)", "CSV (Separate files)", "JSON"],
            horizontal=True
        )
        
        if st.button("📥 Export Data", type="primary", width='stretch'):
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if export_format == "Excel (.xlsx)":
                output_file = f"medical_export_{timestamp}.xlsx"
                pipeline.export_to_excel(output_file)
                
                with open(output_file, 'rb') as f:
                    st.download_button(
                        label="⬇️ Download Excel File",
                        data=f,
                        file_name=output_file,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        width='stretch'
                    )
            
            elif export_format == "CSV (Separate files)":
                # Export patients
                patients_csv = patients.to_csv(index=False)
                st.download_button(
                    label="⬇️ Download Patients CSV",
                    data=patients_csv,
                    file_name=f"patients_{timestamp}.csv",
                    mime="text/csv",
                    width='stretch'
                )
                
                # Export tests
                tests_csv = tests.to_csv(index=False)
                st.download_button(
                    label="⬇️ Download Tests CSV",
                    data=tests_csv,
                    file_name=f"tests_{timestamp}.csv",
                    mime="text/csv",
                    width='stretch'
                )
            
            else:  # JSON
                import json
                
                data = {
                    'patients': patients.to_dict('records'),
                    'tests': tests.to_dict('records'),
                    'exported_at': datetime.now().isoformat()
                }
                
                json_str = json.dumps(data, indent=2, default=str)
                
                st.download_button(
                    label="⬇️ Download JSON File",
                    data=json_str,
                    file_name=f"medical_data_{timestamp}.json",
                    mime="application/json",
                    width='stretch'
                )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        🏥 Medical Document Processing System | Powered by Docling + Gemini AI
    </div>
    """,
    unsafe_allow_html=True
)
