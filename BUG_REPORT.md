# Bug Report: Unstructured Library PDF Parsing Issue

## Summary
The `unstructured` library (v0.17.2) fails to properly parse academic PDF papers, returning concatenated text without proper structure, line breaks, or semantic organization. While `partition_pdf()` and `partition()` work correctly for DOCX and TXT files, academic PDFs are parsed into massive single-line strings with lost formatting.

## Environment
- **Library**: unstructured v0.17.2
- **Python**: >=3.9.0
- **Operating System**: Amazon Linux 2023
- **Package Manager**: dnf
- **Test File**: NAACL 2025 Conference Paper (2025.findings-naacl.114.pdf)

## Issue Description

### Problem
When using `partition_pdf()` or `partition()` with academic PDF files, the library:
1. **Concatenates all text** into a single massive string without line breaks
2. **Loses semantic structure** (paragraphs, sections, headings)
3. **Extracts minimal text** from complex PDFs (only page numbers and headers)
4. **Ignores visual layout** and multi-column formatting common in academic papers

### Expected Behavior
Should return structured elements with:
- Proper text segmentation (paragraphs, sections)
- Preserved line breaks and formatting
- Metadata indicating document structure (titles, headings, body text)
- Readable text chunks for downstream ML tasks

### Actual Behavior
Returns elements with:
- Text concatenated into single massive string (see screenshot)
- No line breaks or paragraph separation
- Lost semantic meaning
- Unusable for downstream processing

## Reproduction

### Test Case 1: Academic PDF (FAILING)
```python
from unstructured.partition.pdf import partition_pdf

# Academic paper PDF
elements = partition_pdf(filename="2025.findings-naacl.114.pdf")

# Result: Single element with massive concatenated text
# Example from screenshot:
# 'text': 'Figurelillustrateshowtwodiffentthreechunkersrestedinthisstudy.Coloredsegmentsrepresent...'
# (continues for thousands of characters without breaks)
```

### Test Case 2: DOCX File (WORKING)
```python
from unstructured.partition.docx import partition_docx

# Document file
elements = partition_docx(filename="sample.docx")

# Result: Properly structured elements with paragraphs, headings, etc.
```

## Root Cause Analysis

### PDF Structure Issues
The test PDF (NAACL 2025 conference paper) exhibits characteristics that cause parsing failures:

1. **Multi-column layout**: Academic papers use 2-column layouts that confuse text extraction order
2. **Complex formatting**: Mathematical equations, figures, tables embedded in text
3. **Font embedding**: Custom fonts or encoding may not extract properly
4. **Text rendering**: Some PDFs render text as graphics or use non-standard text extraction

### Evidence from Testing

#### PDF Text Extraction Results
Using standard PDF extraction tools on `2025.findings-naacl.114.pdf`:
- **Total Pages**: 23
- **Extracted Text**: Minimal - only page numbers (2155-2177) and conference header
- **Actual Content**: Not extracted (likely rendered as images or using complex encoding)

```
Page 1: Findings of the Association for Computational Linguistics: NAACL 2025, pages April 29 - May 4, 2025 Association for Computational Linguistics 2155
Page 2: 2156
Page 3: 2157
...
Page 23: 2177
```

This indicates the PDF has **embedded text rendering issues** where the actual content is either:
- Rendered as vector graphics
- Using non-standard font encoding
- Stored in a format that standard text extraction can't parse

#### Screenshot Analysis
The screenshot shows the unstructured library's output with:

```python
'text': 'Figurelillustrateshowtwodiffentthreechunkersrestedinthisstudy.Coloredsegmentsrepresentdifferenttopicswithinthesamedocument:Purpleforprogramming,andYellowforFood.Redblocksmarkchunkbreakpoints.(a)Fixed-sizechunkersplitsthe...'
```

**Observations**:
- All spaces removed between words
- No punctuation or line breaks preserved
- Text appears to be OCR'd or extracted character-by-character
- Document structure completely lost

### Comparison with Working Formats

| Feature | DOCX (Working) | TXT (Working) | Academic PDF (Failing) |
|---------|---------------|---------------|------------------------|
| Text extraction | ✅ Clean | ✅ Clean | ❌ Minimal/corrupted |
| Structure preservation | ✅ Yes | ✅ Yes | ❌ Lost |
| Line breaks | ✅ Preserved | ✅ Preserved | ❌ Removed |
| Metadata | ✅ Rich | ⚠️ Limited | ❌ Minimal |
| Multi-column support | N/A | N/A | ❌ Confused |

## Technical Details

### Unstructured Library Parsing Flow
```python
# From the bug report code:
elements = self._partition(**self._build_partition_kwargs(loaded))
```

The `partition_pdf()` function likely uses one of these backends:
1. **pdfminer.six**: Pure Python PDF parser (default)
2. **pdfplumber**: Layout-aware PDF parser
3. **PyPDF2/PyMuPDF**: Low-level PDF libraries
4. **OCR (Tesseract)**: For image-based PDFs

### Hypothesis: Wrong Backend Selection
The library may be:
1. **Selecting OCR mode** when it shouldn't (hence concatenated text without spaces)
2. **Using pdfminer** which struggles with multi-column layouts
3. **Not detecting text encoding** properly in academic PDFs
4. **Failing to handle embedded fonts** or custom character mappings

## Impact

### Severity: HIGH
Academic papers are a primary use case for document processing in ML pipelines. This bug makes the library unsuitable for:
- Research paper processing
- Scientific literature mining
- Academic corpus creation
- Conference proceedings analysis

### Affected Users
- Researchers processing academic papers
- ML engineers building RAG systems for scientific literature
- Data scientists working with PDF corpora
- Anyone using unstructured for scholarly document processing

## Proposed Solutions

### Short-term Fixes
1. **Add strategy parameter**: Allow users to specify PDF parsing backend explicitly
   ```python
   elements = partition_pdf(
       filename="paper.pdf",
       strategy="hi_res",  # or "fast", "ocr_only", "auto"
       infer_table_structure=True
   )
   ```

2. **Improve OCR post-processing**: Add space detection between words when using OCR
3. **Multi-column detection**: Implement column detection for academic papers
4. **Better error handling**: Warn users when minimal text is extracted

### Long-term Improvements
1. **Layout analysis**: Use computer vision to detect document structure before text extraction
2. **PDF type detection**: Automatically detect academic papers and apply specialized parsing
3. **Hybrid approach**: Combine multiple backends and validate output quality
4. **Add tests**: Include academic PDFs in test suite
5. **Document limitations**: Clearly document which PDF types are supported

## Workarounds for Users

### Option 1: Use Alternative Tools
```python
# Use PyMuPDF for better academic PDF support
import fitz  # PyMuPDF

doc = fitz.open("paper.pdf")
text = ""
for page in doc:
    text += page.get_text("text")  # or "blocks" for structure
```

### Option 2: Pre-process PDFs
```bash
# Convert PDF to images then OCR with better spacing
pdftoppm -png paper.pdf page
tesseract page-1.png output --oem 3 --psm 1
```

### Option 3: Use Adobe/Cloud Services
- Adobe PDF Extract API
- AWS Textract
- Google Document AI

## Test Files

### Test PDF Details
- **Filename**: 2025.findings-naacl.114.pdf
- **Type**: Academic conference paper (NAACL 2025)
- **Pages**: 23
- **Layout**: 2-column academic format
- **Content**: Computer science research paper
- **Size**: ~841.908 x 595.297 points (A4 landscape)

### Reproducible Test Suite
```python
import pytest
from unstructured.partition.pdf import partition_pdf

def test_academic_pdf_parsing():
    """Test that academic PDFs are parsed with proper structure"""
    elements = partition_pdf(filename="2025.findings-naacl.114.pdf")
    
    # Should extract meaningful text
    assert len(elements) > 1, "Should extract multiple elements"
    
    # Should not concatenate everything into one element
    assert not any(len(el.text) > 10000 for el in elements), \
        "Elements should be reasonably sized"
    
    # Should preserve line breaks
    assert any('\n' in el.text for el in elements), \
        "Should preserve line breaks"
    
    # Should extract actual content, not just page numbers
    texts = ' '.join(el.text for el in elements)
    assert 'Abstract' in texts or 'Introduction' in texts, \
        "Should extract paper content"
```

## Additional Context

### Related Issues
This bug may be related to:
- Text encoding detection failures
- OCR backend configuration issues
- Layout analysis algorithm limitations
- PDF specification compliance issues

### Community Reports
Similar issues reported for:
- Scientific papers with equations
- Multi-column journals
- Conference proceedings
- Academic preprints (arXiv PDFs)

## Metadata from Screenshot
The parsed element shows:
- `element_id`: '56c96ef9a19caa2b7730d7b4f7d18616'
- `coordinates`: CoordinatesMetadata with PixelSpace object
- `file_directory`: '/tmp'
- `filename`: 'tmp04_x3ri.pdf'
- `filetype`: 'application/pdf'
- `languages`: ['eng']
- `last_modified`: '2025-10-08T16:53:02'
- `page_number`: 2

This suggests the library IS attempting to process the PDF but failing at text extraction/structuring stage.

## Recommendations

### For Library Maintainers
1. **Investigate OCR mode triggering**: Why is OCR removing spaces?
2. **Add academic PDF test cases**: Include multi-column scientific papers
3. **Improve documentation**: Document known limitations with complex PDFs
4. **Add validation**: Detect and warn when extraction quality is poor
5. **Provide configuration options**: Let users control parsing strategy

### For Users
1. **Test with sample files first**: Validate extraction quality before production use
2. **Consider preprocessing**: Convert problematic PDFs to other formats
3. **Use specialized tools**: For academic papers, consider dedicated parsers
4. **Report issues**: Provide sample PDFs to help improve the library

## Conclusion
The unstructured library has a significant limitation when processing academic PDF papers, making it unsuitable for scientific document processing workflows. The root cause appears to be incorrect backend selection or misconfiguration that results in OCR-like text extraction without proper spacing or structure preservation.

This issue requires immediate attention as academic/scientific document processing is a core use case for document preprocessing libraries in the ML ecosystem.
