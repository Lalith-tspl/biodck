# Architecture Overview

## System Summary

AI-powered medical document processing platform that:
- Extracts text and tables from PDFs/images
- Uses Gemini AI to convert text into structured medical data
- Stores data in SQLite
- Provides visual dashboards and exports
- Exposes a lightweight OCR + Markdown FastAPI service for reuse

## Tech Stack

- Language: Python 3.11+
- Core libs: pandas, numpy, matplotlib, seaborn, plotly
- OCR/Text: PyMuPDF (pymupdf), pymupdf4llm, img2pdf
- API: FastAPI (+CORS), asyncio, concurrent.futures
- UI: Streamlit
- AI: google-generativeai (Gemini)
- Optional: langextract
- Storage: SQLite (default file: medical_data.db)

## Project Structure

```
root/
├── src/
│   ├── fastapi_ocr_processor.py
│   ├── medical_document_processor.py
│   ├── medical_web_app.py
│   ├── dynamic_visualizer.py
│   ├── ai_graph_gen.py
│   └── langextract_medical_processor.py
├── docs/
│   ├── ARCHITECTURE.md   # This file
│   └── API.md            # FastAPI routes and usage
├── archive/              # demos, tests, utilities
├── requirements.txt
└── medical_web_data.db / medical_data.db (created at runtime)
```

## High-Level Flow

1) Input document (PDF/Image/Text)
2) OCR and Markdown conversion
3) AI-based medical data extraction (Gemini)
4) Persist to SQLite (patients, tests, documents, dynamic parameters)
5) Visualization (patient dashboards, comparisons, population analysis)
6) Export (Excel)

## Components

- FastAPI OCR Service (src/fastapi_ocr_processor.py)
  - Endpoints for file upload, progress, markdown download, cleanup, health
  - Converts inputs → per-page processing → merged markdown
  - Enhanced table detection, markdown cleaning, progress tracking
  - Concurrency via ThreadPoolExecutor; careful Windows file-handle handling

- Core Pipeline (src/medical_document_processor.py)
  - MedicalDatabase: SQLite CRUD and schema (patients, blood_tests, documents, document_sections, test_parameters)
  - DocumentProcessor: integrates OCR service via process_file_sync
  - MedicalDataExtractor: uses Gemini to extract patient_info, blood_test_results, all_parameters
  - MedicalVisualizer: builds dashboards and summaries
  - MedicalProcessingPipeline: orchestrates end-to-end flow; batch processing; exports Excel

- Visualization Helpers
  - dynamic_visualizer.py: generate_dynamic_charts, create_comparison_chart, get_available_parameters
  - ai_graph_gen.py: AIGraphGenerator to ask Gemini for custom plotting code; optional dynamic visualizer

- Optional Extractor
  - langextract_medical_processor.py: MedicalLangExtractor using LangExtract + Gemini with grounded examples

- Web UI
  - medical_web_app.py: Streamlit interface wrapping the pipeline, interactive charts

## Data Model (Key Tables)

- patients
  - patient_id (PK), name, age, gender, contact, created_at

- blood_tests
  - test_id (PK), patient_id (FK), test_date, uploaded_file, raw_data(JSON), created_at
  - plus flexible scalar columns for common analytes (e.g., glucose, cholesterol)

- documents
  - doc_id (PK), patient_id (FK), file_name, file_type, file_path, processed_text, uploaded_at

- document_sections
  - hierarchical sections extracted from markdown (heading levels, title, content_text)

- test_parameters
  - test_id (FK), parameter_name, normalized_name, value, value_text, unit, ref_min, ref_max, category, raw_name

Notes:
- Dynamic parameters persist in long format in test_parameters; wide pivots generated on export
- Bulk insert helpers used for performance

## Detailed Per-File Responsibilities

- src/fastapi_ocr_processor.py
  - app: FastAPI app with CORS
  - has_embedded_text: detect native text in PDFs
  - clean_markdown: normalize and preserve table formatting
  - enhance_table_detection: heuristic table assembly from PyMuPDF layout
  - process_single_page: page-level extraction with fallbacks
  - process_file: split PDF → parallel per-page processing → combine → clean
  - extract_tables_from_markdown: parse markdown tables to DataFrames
  - extract_sections_from_markdown: heading-based sections
  - process_file_sync: sync wrapper to integrate into pipeline
  - Endpoints:
    - POST /upload/
    - GET /progress/{file_id}
    - GET /download-markdown/{md_id}
    - DELETE /cleanup/{file_id}
    - GET /health

- src/medical_document_processor.py
  - MedicalDatabase: manages SQLite connection, schema, CRUD, bulk inserts, exports
  - DocumentProcessor: wraps the OCR service locally; PyMuPDF fallback
  - MedicalDataExtractor: Gemini-driven extraction to structured dicts
  - MedicalVisualizer: dashboards, summaries
  - MedicalProcessingPipeline:
    - process_single_document(file_path)
      - OCR → AI extraction → DB persist (patients, documents, tests, parameters) → visualize → summary
    - process_multiple_documents(file_paths)
    - show_patient_report(patient_id)
    - export_to_excel(output_file)
    - close()

- src/dynamic_visualizer.py
  - generate_dynamic_charts(df): auto-groups params by category; dynamic subplots; normal range overlays
  - create_comparison_chart(df, param1, param2): dual-axis comparison
  - get_available_parameters(df): discover numeric columns (excluding reserved)

- src/ai_graph_gen.py
  - AIGraphGenerator(api_key):
    - generate_visualization_code(parameters, patient_info)
    - execute_generated_code(code, parameters_data, patient_info)
  - Optional DynamicMedicalVisualizer may be present for higher-level dynamic charts

- src/langextract_medical_processor.py
  - MedicalLangExtractor(api_key, model_id): prompt, examples, extraction configuration for grounded entities

- src/medical_web_app.py
  - Streamlit UI; uses MedicalProcessingPipeline, dynamic_visualizer, AIGraphGenerator

## Concurrency & Reliability

- Per-page processing with small thread pools on Windows to avoid file locks
- Progress stored in-memory per file_id; accessible via GET /progress/{file_id}
- Fallbacks: markdown → text extraction; OCR bypass on Windows; PyMuPDF-only fallback in pipeline
- Cleanup endpoint to release memory

## Configuration

- Gemini API Key
  - Pass into MedicalProcessingPipeline("YOUR_API_KEY")
  - Or configure google.generativeai before use

- Running Services
  - FastAPI (from project root):
    - uvicorn src.fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
  - Streamlit UI:
    - streamlit run src/medical_web_app.py

## Integration Options

- As a microservice: call FastAPI endpoints from other apps (see docs/API.md)
- As a library: import MedicalProcessingPipeline and call process_single_document/process_multiple_documents

## Security & CORS

- CORS allows all origins by default in FastAPI (adjust for production)
- No authentication built-in; place service behind gateway/proxy for production

## Limitations & Notes

- In-memory storage for markdown and progress (stateless/pod-ephemeral)
- Windows-specific timing/GC workarounds for file handles
- OCR output quality depends on input document clarity
