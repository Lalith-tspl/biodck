"""
Sample Medical Report Generator
Creates synthetic blood test reports for testing the system
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from datetime import datetime, timedelta
import random
import os

def generate_sample_blood_report(output_file: str, patient_name: str, age: int, gender: str):
    """
    Generate a realistic blood test report PDF
    
    Args:
        output_file: Path for output PDF
        patient_name: Patient name
        age: Patient age
        gender: M/F
    """
    
    # Create PDF
    doc = SimpleDocTemplate(output_file, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    # Header
    title = Paragraph("<b>MEDICAL DIAGNOSTIC LABORATORY</b>", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    subtitle = Paragraph("<b>Blood Test Report</b>", styles['Heading2'])
    elements.append(subtitle)
    elements.append(Spacer(1, 0.3*inch))
    
    # Patient Info
    patient_info = [
        ['Patient Information', ''],
        ['Name:', patient_name],
        ['Age:', f'{age} years'],
        ['Gender:', 'Male' if gender == 'M' else 'Female'],
        ['Report Date:', datetime.now().strftime('%Y-%m-%d')],
        ['Lab ID:', f'LAB{random.randint(10000, 99999)}']
    ]
    
    patient_table = Table(patient_info, colWidths=[2*inch, 4*inch])
    patient_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(patient_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Generate realistic blood test values
    # Normal ranges with some random variation
    base_values = {
        'Hemoglobin': (13.5 + random.uniform(-2, 2), '13.5-17.5', 'g/dL'),
        'WBC Count': (7.5 + random.uniform(-2, 3), '4.5-11.0', '10³/μL'),
        'RBC Count': (4.7 + random.uniform(-0.5, 0.5), '4.5-5.5', '10⁶/μL'),
        'Platelet Count': (250 + random.uniform(-50, 100), '150-400', '10³/μL'),
        'Glucose (Fasting)': (95 + random.uniform(-15, 25), '70-100', 'mg/dL'),
        'Total Cholesterol': (185 + random.uniform(-30, 50), '<200', 'mg/dL'),
        'Triglycerides': (130 + random.uniform(-40, 60), '<150', 'mg/dL'),
        'Creatinine': (1.0 + random.uniform(-0.2, 0.3), '0.7-1.3', 'mg/dL'),
        'ALT (SGPT)': (30 + random.uniform(-10, 20), '<40', 'U/L'),
        'AST (SGOT)': (28 + random.uniform(-8, 18), '<40', 'U/L'),
    }
    
    # Test Results Table
    test_data = [
        ['Test Name', 'Result', 'Reference Range', 'Unit', 'Status']
    ]
    
    for test_name, (value, ref_range, unit) in base_values.items():
        # Determine if abnormal
        if 'Cholesterol' in test_name:
            status = '⚠ High' if value > 200 else '✓ Normal'
        elif 'Glucose' in test_name:
            status = '⚠ High' if value > 100 else '✓ Normal'
        elif 'Hemoglobin' in test_name:
            status = '⚠ Low' if value < 12 else '✓ Normal'
        elif 'Triglycerides' in test_name:
            status = '⚠ High' if value > 150 else '✓ Normal'
        elif 'ALT' in test_name or 'AST' in test_name:
            status = '⚠ High' if value > 40 else '✓ Normal'
        else:
            status = '✓ Normal'
        
        test_data.append([
            test_name,
            f'{value:.2f}',
            ref_range,
            unit,
            status
        ])
    
    test_table = Table(test_data, colWidths=[2*inch, 1*inch, 1.2*inch, 0.8*inch, 1*inch])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E74C3C')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
    ]))
    
    elements.append(Paragraph("<b>Test Results</b>", styles['Heading3']))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(test_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Notes
    notes = Paragraph(
        "<b>Clinical Notes:</b><br/>"
        "All tests performed using standard laboratory protocols. "
        "Please consult your physician for interpretation of results. "
        "Values marked with ⚠ are outside normal reference range.",
        styles['Normal']
    )
    elements.append(notes)
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    footer = Paragraph(
        f"<i>Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>"
        "Medical Diagnostic Laboratory | Contact: +1-555-0123 | lab@medical.com</i>",
        styles['Normal']
    )
    elements.append(Spacer(1, 0.3*inch))
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    print(f"✅ Generated: {output_file}")

def generate_sample_dataset(num_patients: int = 5):
    """
    Generate multiple sample reports for testing
    
    Args:
        num_patients: Number of sample reports to generate
    """
    print(f"\n{'='*60}")
    print(f"📄 GENERATING {num_patients} SAMPLE BLOOD REPORTS")
    print(f"{'='*60}\n")
    
    # Check if reportlab is installed
    try:
        from reportlab.lib.pagesizes import letter
    except ImportError:
        print("❌ ReportLab not installed!")
        print("\n📦 Install with: pip install reportlab")
        print("\nAlternatively, use your own real blood test reports (PDF/images)")
        return
    
    # Create output directory
    output_dir = "sample_reports"
    os.makedirs(output_dir, exist_ok=True)
    
    # Sample names
    names = [
        ("John Smith", 45, "M"),
        ("Sarah Johnson", 32, "F"),
        ("Michael Brown", 58, "M"),
        ("Emily Davis", 28, "F"),
        ("Robert Wilson", 51, "M"),
        ("Jennifer Martinez", 39, "F"),
        ("David Anderson", 44, "M"),
        ("Lisa Taylor", 36, "F"),
        ("James Thomas", 62, "M"),
        ("Maria Garcia", 29, "F")
    ]
    
    generated_files = []
    
    for i in range(num_patients):
        name, age, gender = names[i % len(names)]
        output_file = os.path.join(output_dir, f"blood_report_{i+1}_{name.replace(' ', '_')}.pdf")
        
        generate_sample_blood_report(output_file, name, age, gender)
        generated_files.append(output_file)
    
    print(f"\n{'='*60}")
    print(f"✅ GENERATION COMPLETE!")
    print(f"{'='*60}")
    print(f"\n📁 Location: {os.path.abspath(output_dir)}/")
    print(f"📄 Generated {len(generated_files)} reports")
    
    print(f"\n💡 Next steps:")
    print(f"   1. Run: python quick_start_demo.py")
    print(f"   2. Or: streamlit run medical_web_app.py")
    print(f"   3. Upload files from '{output_dir}/' folder")
    
    return generated_files

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║   SAMPLE MEDICAL REPORT GENERATOR                          ║
    ║   Creates realistic blood test reports for testing         ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Ask how many reports to generate
    try:
        num = int(input("\n📝 How many sample reports to generate? (1-20): ").strip())
        num = max(1, min(20, num))  # Limit 1-20
    except:
        num = 5
        print(f"Using default: {num} reports")
    
    generate_sample_dataset(num)
