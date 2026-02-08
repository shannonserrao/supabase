# GitHub Issue Template for Unstructured Library

## Title
`partition_pdf()` fails on academic PDFs - returns concatenated text without spacing or structure

## Bug Description
The `unstructured` library (v0.17.2) fails to properly parse academic PDF papers. While `partition_pdf()` and `partition()` work correctly for DOCX and TXT files, academic PDFs are parsed into massive single-line strings with concatenated words (no spaces), lost formatting, and no semantic structure.

## Environment
- **unstructured version**: 0.17.2
- **Python version**: 3.9+
- **Operating System**: Amazon Linux 2023
- **PDF Type**: Academic conference paper (NAACL 2025)

## To Reproduce

### Sample Code
```python
from unstructured.partition.pdf import partition_pdf

# Partition academic PDF
elements = partition_pdf(filename="2025.findings-naacl.114.pdf")

# Expected: Multiple structured elements with proper text segmentation
# Actual: Single massive element with concatenated text
print(f"Elements: {len(elements)}")
print(f"First element text: {elements[0].text[:200]}")
```

### Actual Output
```python
Elements: 1
First element text: 'Figurelillustrateshowtwodiffentthreechunkersrestedinthisstudy.Coloredsegmentsrepresentdifferenttopicswithinthesamedocument:Purpleforprogramming,andYellowforFood.Redblocksmarkchunkbreakpoints...'
```

### Expected Output
```python
Elements: 15+
First element text: 'Figure 1 illustrates how two different chunkers tested in this study. Colored segments represent different topics within the same document: Purple for programming, and Yellow for Food...'
```

## The Problem

### 1. Text Concatenation Without Spaces
Words are merged together:
- `"Figurelillustrateshowtwodiffentthree"` instead of `"Figure 1 illustrates how two different three"`
- `"Purpleforprogramming"` instead of `"Purple for programming"`

### 2. Complete Loss of Structure
- No paragraph breaks
- No line breaks preserved
- No semantic segmentation (headings, sections)
- Everything dumped into single massive element

### 3. Minimal Text Extraction
Standard PDF text extraction only returns:
- Page numbers (2155-2177)
- Conference headers
- **Missing**: Abstract, Introduction, Body text, References (~99.5% of content)

## Root Cause Analysis

### PDF Text Extraction Failure
Using standard PDF extraction on the test file:
```
Page 1: Findings of the Association for Computational Linguistics: NAACL 2025...
Page 2: 2156
Page 3: 2157
...
Page 23: 2177
```

**Extraction rate: ~0.5%** (only headers and page numbers)

This indicates the PDF has:
- Embedded fonts with non-standard encoding
- Text rendered as vector graphics
- Complex multi-column layout (2-column academic format)

### Fallback to OCR Without Proper Post-Processing
When text extraction fails, the library appears to:
1. Fall back to OCR mode (Tesseract)
2. Extract character sequences without word boundaries
3. Lose spacing information: `"thequick"` instead of `"the quick"`
4. Ignore multi-column layout (merges columns incorrectly)
5. Skip semantic segmentation entirely

## Evidence

### Screenshot
See attached screenshot showing the actual output from the library with concatenated text and metadata.

### Test PDF
**File**: `2025.findings-naacl.114.pdf`
- Type: NAACL 2025 Conference Paper
- Pages: 23
- Layout: 2-column academic format
- Content: Research paper on chunking strategies

(PDF file attached)

## Impact

### Severity: HIGH 🔴

This bug makes the library **completely unusable** for:
- ❌ Academic paper processing
- ❌ Scientific literature mining
- ❌ Research corpus creation
- ❌ Conference proceedings analysis
- ❌ RAG systems for scholarly documents
- ❌ Any multi-column document processing

### Affected Use Cases
- Researchers processing papers for ML datasets
- Document intelligence pipelines
- Literature review automation
- Scientific knowledge extraction

## Minimal Reproduction

### Test Case
```python
from unstructured.partition.pdf import partition_pdf

def test_academic_pdf_parsing():
    """Test that should pass but currently fails"""
    
    elements = partition_pdf(filename="2025.findings-naacl.114.pdf")
    
    # Test 1: Should extract multiple elements
    assert len(elements) > 5, f"Expected >5 elements, got {len(elements)}"
    
    # Test 2: Should preserve line breaks
    assert any('\n' in e.text for e in elements), "No line breaks preserved"
    
    # Test 3: Should not concatenate words
    concatenated = sum(
        sum(1 for i in range(len(e.text)-1) 
            if e.text[i].islower() and e.text[i+1].isupper())
        for e in elements
    )
    assert concatenated < 10, f"Found {concatenated} concatenated words"
    
    # Test 4: Should extract actual content (not just page numbers)
    all_text = ' '.join(e.text for e in elements)
    assert len(all_text) > 10000, f"Only extracted {len(all_text)} chars"

# This test will FAIL with current implementation
test_academic_pdf_parsing()
```

### Current Test Results
```
❌ FAIL: Expected >5 elements, got 1
❌ FAIL: No line breaks preserved
❌ FAIL: Found 50+ concatenated words
❌ FAIL: Only extracted 986 chars (expected >10,000)
```

## Comparison with Working Formats

| Feature | DOCX ✅ | TXT ✅ | Academic PDF ❌ |
|---------|---------|--------|-----------------|
| Text extraction | Clean | Clean | Minimal/corrupted |
| Structure preservation | Yes | Yes | Lost |
| Line breaks | Preserved | Preserved | Removed |
| Word spacing | Correct | Correct | Lost |
| Multi-column support | N/A | N/A | Confused |

## Proposed Solutions

### Short-term Fixes
1. **Add explicit strategy parameter**
   ```python
   partition_pdf(
       filename="paper.pdf",
       strategy="hi_res",  # Force high-resolution processing
       ocr_languages="eng",
       extract_images_in_pdf=True
   )
   ```

2. **Improve OCR post-processing**
   - Add word boundary detection
   - Preserve spacing between characters
   - Implement space insertion heuristics

3. **Multi-column detection**
   - Detect 2-column layout before extraction
   - Extract columns separately
   - Merge in correct reading order

4. **Better error handling**
   - Warn when minimal text extracted (<10% expected)
   - Suggest alternative tools for problematic PDFs
   - Return confidence scores for extraction quality

### Long-term Improvements
1. **Layout analysis** using computer vision (Detectron2, LayoutLM)
2. **PDF type detection** to apply specialized parsing strategies
3. **Hybrid approach** combining multiple backends with quality validation
4. **Academic PDF test suite** in CI/CD pipeline
5. **Document known limitations** clearly in documentation

## Workarounds for Users

### Option 1: PyMuPDF (Better for Complex PDFs)
```python
import fitz  # PyMuPDF

doc = fitz.open("paper.pdf")
text = ""
for page in doc:
    # Extract with layout preservation
    text += page.get_text("text")
```

### Option 2: Adobe PDF Services API
```python
# Use cloud service with better PDF support
from adobe.pdfservices.operation.auth.credentials import Credentials
from adobe.pdfservices.operation.pdfops.extract_pdf_operation import ExtractPDFOperation
```

### Option 3: Pre-convert PDFs
```bash
# Convert PDF to DOCX first (loses some formatting but preserves text)
pandoc paper.pdf -o paper.docx
```

## Additional Context

### Metadata from Actual Run
```python
{
    'element_id': '56c96ef9a19caa2b7730d7b4f7d18616',
    'file_directory': '/tmp',
    'filename': 'tmp04_x3ri.pdf',
    'filetype': 'application/pdf',
    'languages': ['eng'],
    'page_number': 2,
    'coordinates': 'CoordinatesMetadata(...)',
    # Text field contains massive concatenated string
}
```

### Related Issues
This may be related to or affect:
- PDFs with mathematical equations
- Multi-column journals
- Scientific preprints (arXiv PDFs)
- Technical documentation
- Any PDF with custom fonts

## Attachments
1. Sample PDF: `2025.findings-naacl.114.pdf`
2. Screenshot: showing concatenated output
3. Test case: `test_academic_pdf_parsing.py`
4. Full analysis: See bug report document

## Questions for Maintainers

1. Which PDF backend is used by default for text extraction?
2. Under what conditions does the library fall back to OCR?
3. Is there a quality threshold that triggers OCR mode?
4. Can users manually specify the extraction backend?
5. Are there plans to support multi-column layout detection?

## References
- Unstructured Documentation: https://unstructured-io.github.io/unstructured/
- Similar issues reported for scientific papers
- Related to text encoding/font embedding issues

---

**Note**: I'm happy to provide additional testing, sample files, or clarification. This is a critical issue for academic document processing workflows.
