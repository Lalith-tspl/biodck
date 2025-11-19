"""
Enhanced Medical Data Extraction using LangExtract
Provides precise source grounding and visual highlighting for medical entities
"""

import langextract as lx
import textwrap
from typing import Dict, List, Any, Optional
import json
from pathlib import Path
import google.generativeai as genai


class MedicalLangExtractor:
    """
    Uses LangExtract for precise medical entity extraction with source grounding
    """
    
    def __init__(self, api_key: str, model_id: str = "gemini-2.0-flash-exp"):
        """
        Initialize the LangExtract medical extractor
        
        Args:
            api_key: Google Gemini API key
            model_id: Gemini model to use (gemini-2.0-flash-exp recommended)
        """
        self.api_key = api_key
        self.model_id = model_id
        genai.configure(api_key=api_key)
        
        # Define extraction task
        self.prompt = self._create_medical_prompt()
        self.examples = self._create_medical_examples()
    
    def _create_medical_prompt(self) -> str:
        """Create the extraction prompt for medical documents"""
        return textwrap.dedent("""\
            Extract patient information, blood test results, and clinical findings from medical reports.
            Use exact text for extractions. Do not paraphrase or overlap entities.
            Provide meaningful attributes for each entity to add medical context.
            
            Extract the following entity types:
            - patient_info: Patient demographic details (name, age, gender, contact)
            - blood_test: Laboratory test results with values and units
            - clinical_finding: Abnormal values, diagnoses, or medical observations
            - metadata: Document metadata (test date, lab name, doctor name)
            
            For each extraction, include relevant attributes like:
            - value: The measured value
            - unit: The measurement unit
            - reference_range: Normal range if mentioned
            - status: "normal", "high", "low", or "critical" if applicable
            - clinical_significance: Brief interpretation if stated in document
        """)
    
    def _create_medical_examples(self) -> List[lx.data.ExampleData]:
        """Create few-shot examples for medical extraction"""
        return [
            lx.data.ExampleData(
                text=textwrap.dedent("""\
                    Patient Name: John Smith
                    Age: 45 years | Gender: Male | Contact: 555-0123
                    Test Date: January 15, 2025
                    
                    BLOOD TEST RESULTS:
                    Hemoglobin: 14.2 g/dL (Normal Range: 13.5-17.5)
                    Glucose (Fasting): 125 mg/dL (Normal: 70-100) - HIGH
                    Total Cholesterol: 185 mg/dL (Normal: <200)
                    WBC Count: 7,500 cells/μL (Normal: 4,000-11,000)
                    
                    Clinical Notes: Patient shows elevated fasting glucose. 
                    Consider diabetes screening. Recommend lifestyle modifications.
                """),
                extractions=[
                    # Patient Information
                    lx.data.Extraction(
                        extraction_class="patient_info",
                        extraction_text="Patient Name: John Smith",
                        attributes={
                            "field": "name",
                            "value": "John Smith",
                            "data_type": "string"
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="patient_info",
                        extraction_text="Age: 45 years",
                        attributes={
                            "field": "age",
                            "value": "45",
                            "unit": "years",
                            "data_type": "integer"
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="patient_info",
                        extraction_text="Gender: Male",
                        attributes={
                            "field": "gender",
                            "value": "M",
                            "data_type": "string"
                        }
                    ),
                    
                    # Metadata
                    lx.data.Extraction(
                        extraction_class="metadata",
                        extraction_text="Test Date: January 15, 2025",
                        attributes={
                            "field": "test_date",
                            "value": "2025-01-15",
                            "data_type": "date"
                        }
                    ),
                    
                    # Blood Tests
                    lx.data.Extraction(
                        extraction_class="blood_test",
                        extraction_text="Hemoglobin: 14.2 g/dL (Normal Range: 13.5-17.5)",
                        attributes={
                            "parameter": "hemoglobin",
                            "value": "14.2",
                            "unit": "g/dL",
                            "reference_range": "13.5-17.5",
                            "status": "normal",
                            "clinical_significance": "Within normal limits"
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="blood_test",
                        extraction_text="Glucose (Fasting): 125 mg/dL (Normal: 70-100) - HIGH",
                        attributes={
                            "parameter": "glucose",
                            "value": "125",
                            "unit": "mg/dL",
                            "reference_range": "70-100",
                            "status": "high",
                            "clinical_significance": "Elevated - potential diabetes risk"
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="blood_test",
                        extraction_text="Total Cholesterol: 185 mg/dL (Normal: <200)",
                        attributes={
                            "parameter": "cholesterol",
                            "value": "185",
                            "unit": "mg/dL",
                            "reference_range": "<200",
                            "status": "normal",
                            "clinical_significance": "Within normal limits"
                        }
                    ),
                    lx.data.Extraction(
                        extraction_class="blood_test",
                        extraction_text="WBC Count: 7,500 cells/μL (Normal: 4,000-11,000)",
                        attributes={
                            "parameter": "wbc_count",
                            "value": "7500",
                            "unit": "cells/μL",
                            "reference_range": "4000-11000",
                            "status": "normal",
                            "clinical_significance": "Normal white blood cell count"
                        }
                    ),
                    
                    # Clinical Findings
                    lx.data.Extraction(
                        extraction_class="clinical_finding",
                        extraction_text="Patient shows elevated fasting glucose",
                        attributes={
                            "finding": "elevated_glucose",
                            "severity": "moderate",
                            "recommendation": "diabetes screening"
                        }
                    ),
                ]
            )
        ]
    
    def extract_medical_data(
        self,
        text: str,
        extraction_passes: int = 2,
        max_workers: int = 10,
        max_char_buffer: int = 2000
    ) -> lx.data.AnnotatedDocument:
        """
        Extract medical entities from text using LangExtract
        
        Args:
            text: Medical document text (from OCR)
            extraction_passes: Number of extraction passes (higher = better recall)
            max_workers: Parallel processing workers
            max_char_buffer: Context size for extraction
        
        Returns:
            AnnotatedDocument with all extractions
        """
        print(f"🔍 Extracting medical entities with LangExtract...")
        print(f"   Model: {self.model_id}")
        print(f"   Extraction passes: {extraction_passes}")
        print(f"   Text length: {len(text)} characters")
        
        result = lx.extract(
            text_or_documents=text,
            prompt_description=self.prompt,
            examples=self.examples,
            model_id=self.model_id,
            extraction_passes=extraction_passes,
            max_workers=max_workers,
            max_char_buffer=max_char_buffer
        )
        
        print(f"✅ Extracted {len(result.extractions)} entities")
        return result
    
    def convert_to_structured_data(self, result: lx.data.AnnotatedDocument) -> Dict[str, Any]:
        """
        Convert LangExtract results to structured medical data format
        
        Args:
            result: AnnotatedDocument from LangExtract
        
        Returns:
            Structured dictionary compatible with existing database schema
        """
        structured_data = {
            "patient_info": {},
            "blood_test_results": {},
            "clinical_findings": [],
            "metadata": {},
            "source_grounding": []  # Track exact source locations
        }
        
        # Group extractions by class
        for extraction in result.extractions:
            class_name = extraction.extraction_class
            attributes = extraction.attributes or {}
            
            if class_name == "patient_info":
                field = attributes.get("field", "unknown")
                value = attributes.get("value", extraction.extraction_text)
                structured_data["patient_info"][field] = value
                
                # Store source grounding
                structured_data["source_grounding"].append({
                    "entity": f"patient_{field}",
                    "text": extraction.extraction_text,
                    "char_start": extraction.char_start,
                    "char_end": extraction.char_end
                })
            
            elif class_name == "blood_test":
                parameter = attributes.get("parameter", "unknown")
                structured_data["blood_test_results"][parameter] = {
                    "value": attributes.get("value"),
                    "unit": attributes.get("unit"),
                    "reference_range": attributes.get("reference_range"),
                    "status": attributes.get("status", "unknown"),
                    "significance": attributes.get("clinical_significance")
                }
                
                # Store source grounding
                structured_data["source_grounding"].append({
                    "entity": f"test_{parameter}",
                    "text": extraction.extraction_text,
                    "char_start": extraction.char_start,
                    "char_end": extraction.char_end
                })
            
            elif class_name == "clinical_finding":
                structured_data["clinical_findings"].append({
                    "finding": attributes.get("finding", extraction.extraction_text),
                    "severity": attributes.get("severity"),
                    "recommendation": attributes.get("recommendation"),
                    "source_text": extraction.extraction_text
                })
            
            elif class_name == "metadata":
                field = attributes.get("field", "unknown")
                value = attributes.get("value", extraction.extraction_text)
                structured_data["metadata"][field] = value
        
        return structured_data
    
    def save_visualization(
        self,
        result: lx.data.AnnotatedDocument,
        output_dir: str = ".",
        output_name: str = "medical_extraction"
    ) -> str:
        """
        Save interactive HTML visualization of extractions
        
        Args:
            result: AnnotatedDocument from LangExtract
            output_dir: Directory to save files
            output_name: Base name for output files
        
        Returns:
            Path to generated HTML file
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save JSONL file
        jsonl_path = output_path / f"{output_name}.jsonl"
        lx.io.save_annotated_documents([result], output_name=output_name, output_dir=output_dir)
        print(f"💾 Saved extractions to: {jsonl_path}")
        
        # Generate HTML visualization
        html_content = lx.visualize(str(jsonl_path))
        html_path = output_path / f"{output_name}_visualization.html"
        
        with open(html_path, "w", encoding="utf-8") as f:
            if hasattr(html_content, 'data'):
                f.write(html_content.data)  # For Jupyter/Colab
            else:
                f.write(html_content)
        
        print(f"📊 Generated visualization: {html_path}")
        return str(html_path)
    
    def process_document(
        self,
        text: str,
        save_visualization: bool = True,
        output_dir: str = "extractions"
    ) -> tuple[Dict[str, Any], Optional[str]]:
        """
        Complete pipeline: extract + convert + visualize
        
        Args:
            text: Medical document text
            save_visualization: Whether to generate HTML visualization
            output_dir: Directory for output files
        
        Returns:
            Tuple of (structured_data, html_path)
        """
        # Extract entities
        result = self.extract_medical_data(text)
        
        # Convert to structured format
        structured_data = self.convert_to_structured_data(result)
        
        # Generate visualization if requested
        html_path = None
        if save_visualization:
            import time
            timestamp = int(time.time())
            html_path = self.save_visualization(
                result,
                output_dir=output_dir,
                output_name=f"medical_extraction_{timestamp}"
            )
        
        return structured_data, html_path


def demo_langextract():
    """Demo the LangExtract medical processor"""
    
    # Sample medical report text
    sample_text = textwrap.dedent("""\
        MEDICAL LABORATORY REPORT
        
        Patient: Sarah Johnson
        Age: 52 | Gender: Female
        Date of Collection: November 10, 2025
        
        COMPLETE BLOOD COUNT (CBC)
        Hemoglobin: 12.8 g/dL (Normal: 12.0-16.0) - Normal
        RBC Count: 4.2 million/μL (Normal: 4.0-5.5) - Normal
        WBC Count: 12,500 cells/μL (Normal: 4,000-11,000) - ELEVATED
        Platelet Count: 225,000/μL (Normal: 150,000-400,000) - Normal
        
        METABOLIC PANEL
        Glucose (Fasting): 142 mg/dL (Normal: 70-100) - HIGH
        Creatinine: 1.1 mg/dL (Normal: 0.6-1.2) - Normal
        Total Cholesterol: 245 mg/dL (Normal: <200) - HIGH
        LDL Cholesterol: 165 mg/dL (Normal: <100) - HIGH
        HDL Cholesterol: 42 mg/dL (Normal: >60) - LOW
        Triglycerides: 190 mg/dL (Normal: <150) - HIGH
        
        CLINICAL INTERPRETATION:
        Patient presents with elevated fasting glucose suggesting prediabetes.
        Lipid panel shows unfavorable pattern with elevated LDL and low HDL.
        Mild leukocytosis noted - recommend follow-up if persistent.
        
        RECOMMENDATIONS:
        1. Diabetes screening (HbA1c test)
        2. Lifestyle modifications: diet and exercise
        3. Consider statin therapy for cholesterol management
        4. Repeat WBC count in 2 weeks
    """)
    
    # Initialize extractor
    API_KEY = "AIzaSyCUAmj0MLm9jfgWIJhxfcToKkdL6sH2n6M"
    extractor = MedicalLangExtractor(api_key=API_KEY)
    
    # Process document
    print("\n" + "="*60)
    print("LANGEXTRACT MEDICAL PROCESSOR DEMO")
    print("="*60 + "\n")
    
    structured_data, html_path = extractor.process_document(
        text=sample_text,
        save_visualization=True,
        output_dir="langextract_output"
    )
    
    # Display results
    print("\n" + "="*60)
    print("EXTRACTED STRUCTURED DATA")
    print("="*60 + "\n")
    print(json.dumps(structured_data, indent=2))
    
    if html_path:
        print(f"\n✨ Open {html_path} in your browser to see interactive visualization!")
    
    return structured_data, html_path


if __name__ == "__main__":
    demo_langextract()
