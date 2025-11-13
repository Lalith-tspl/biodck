# 📑 Document Structure Extraction Guide

## Overview
The medical document processing system now includes **hierarchical document structure extraction** that captures the organization and layout of medical reports. This feature helps you navigate complex documents and understand their structure.

## Features

### 1. **Hierarchical Structure Storage**
- Extracts document sections with parent-child relationships
- Captures section types (headings, paragraphs, tables, lists)
- Stores section metadata (level, order, page number)
- Records bounding box coordinates for each section

### 2. **Database Schema**
New `document_sections` table:
```sql
CREATE TABLE document_sections (
    section_id INTEGER PRIMARY KEY,
    doc_id INTEGER,                  -- Links to documents table
    parent_section_id INTEGER,       -- Parent section (for hierarchy)
    section_type TEXT,               -- Type: title, text, table, list, etc.
    section_title TEXT,              -- Section heading/title
    section_level INTEGER,           -- Nesting level (0 = root)
    section_order INTEGER,           -- Order in document
    content_text TEXT,               -- Section content
    page_number INTEGER,             -- Page location
    bbox_x0, bbox_y0, bbox_x1, bbox_y1 REAL  -- Bounding box coordinates
)
```

### 3. **UI Navigation**
Three viewing modes in the **Document Structure** tab:

#### 🌳 Tree View
- Hierarchical display with expandable sections
- Shows parent-child relationships
- Icons for different section types
- Expandable content preview

#### 📋 Flat List
- Linear list of all sections
- Shows section order and level
- Full metadata display
- Quick content preview

#### 🏷️ By Type
- Groups sections by type
- Easy filtering (tables, headings, text)
- Compact overview
- Type-specific icons

## How It Works

### Extraction Process
1. **Docling Processing**: When a document is uploaded, Docling parses its structure
2. **Hierarchy Detection**: The system identifies section relationships and nesting
3. **Metadata Capture**: Section types, titles, and positions are recorded
4. **Database Storage**: Sections are stored with their hierarchical relationships

### Code Flow
```python
# 1. Document processing extracts structure
doc_result = doc_processor.process_document(file_path)
sections = doc_result['sections']  # List of section dictionaries

# 2. Sections are stored in database
db.bulk_insert_document_sections(doc_id, sections)

# 3. UI retrieves and displays hierarchy
sections_df = db.get_document_sections(doc_id)
hierarchy = db.get_section_hierarchy(doc_id)  # Tree structure
```

## Usage

### In Web Interface
1. **Upload a medical document** through the main interface
2. **Select a patient** from the sidebar
3. **Navigate to "Document Structure" tab**
4. **Choose a document** from the dropdown
5. **Select view mode** (Tree/Flat/By Type)
6. **Explore sections** by expanding items

### Programmatic Access
```python
from medical_document_processor import MedicalDatabase

db = MedicalDatabase()

# Get all sections for a document
sections_df = db.get_document_sections(doc_id)

# Get hierarchical structure
hierarchy = db.get_section_hierarchy(doc_id)

# Access section data
for section in hierarchy:
    print(f"Title: {section['section_title']}")
    print(f"Type: {section['section_type']}")
    print(f"Level: {section['section_level']}")
    print(f"Content: {section['content_text'][:100]}")
    
    # Access children
    for child in section['children']:
        print(f"  - {child['section_title']}")
```

## Section Types
Common section types extracted from medical documents:
- **title**: Document title or main heading
- **section_header**: Section headings
- **text**: Regular paragraph text
- **table**: Tabular data
- **list_item**: Bulleted or numbered lists
- **caption**: Image or table captions
- **footnote**: Footer notes

## Benefits

### 1. **Better Navigation**
- Quickly jump to specific sections
- Understand document organization
- Find relevant information faster

### 2. **Structured Data Access**
- Programmatic access to document parts
- Extract specific sections for analysis
- Build section-aware search

### 3. **Quality Assurance**
- Verify document completeness
- Check section ordering
- Identify missing sections

### 4. **Future Enhancements**
- Section-aware RAG (Retrieval-Augmented Generation)
- Smart search within sections
- Multi-document comparison by section
- Template matching and validation

## Technical Details

### Docling Integration
The system uses Docling's document model which provides:
- `doc.body.children`: Document structure tree
- `node.label`: Section type
- `node.text`: Section content
- `node.prov`: Provenance (page, bbox)

### Hierarchy Building
```python
def process_node(node, parent_id=None, level=0):
    # Extract node metadata
    section = {
        'parent_section_id': parent_id,
        'section_type': node.label,
        'section_title': extract_title(node),
        'section_level': level,
        'content_text': node.text,
        # ... bbox and page info
    }
    
    # Recursively process children
    for child in node.children:
        process_node(child, parent_id=current_id, level=level+1)
```

## Limitations
- Structure extraction depends on Docling's parsing quality
- Some documents may have limited structure information
- Scanned images may have less accurate structure
- Bounding boxes may not be available for all sections

## Future Roadmap
- ✅ Hierarchical structure extraction
- ✅ Database storage with relationships
- ✅ UI navigation (Tree/Flat/Type views)
- 🔜 Section-aware RAG for AI chat
- 🔜 Section-based search and filtering
- 🔜 Multi-document structure comparison
- 🔜 Template-based validation
- 🔜 Image extraction and display

## Troubleshooting

### No Structure Found
If a document shows "No document structure found":
- The document was processed before this feature was added
- Reprocess the document to extract structure
- Some document formats may not support structure extraction

### Missing Sections
If sections appear incomplete:
- Check the original document quality
- Verify Docling is properly configured
- Try reprocessing with better scan quality

### Performance Issues
For large documents with many sections:
- Use "By Type" view for faster loading
- Collapse unused sections in Tree view
- Consider pagination for very large documents

## Support
For issues or questions about document structure extraction:
1. Check the console logs during document processing
2. Verify the `document_sections` table has data
3. Review the Docling processing output
4. Check for any error messages in the UI

---

**Version**: 1.0  
**Last Updated**: November 2024  
**Feature Status**: ✅ Production Ready
