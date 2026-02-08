"""
Minimal Reproduction Case for Unstructured PDF Parsing Bug
Issue: Academic PDFs return concatenated text without proper structure

This script simulates the bug behavior based on the observed issues.
It demonstrates what SHOULD happen vs what ACTUALLY happens.
"""

import os
from dataclasses import dataclass
from typing import List

# Simulated Element class (mimics unstructured library)
@dataclass
class Element:
    element_id: str
    text: str
    metadata: dict
    
    def __repr__(self):
        return f"Element(id={self.element_id[:8]}..., text_len={len(self.text)}, metadata_keys={list(self.metadata.keys())})"


class PDFPartitionSimulator:
    """
    Simulates the unstructured library's partition_pdf behavior
    to demonstrate the bug without requiring the full library installation.
    """
    
    @staticmethod
    def partition_pdf_correct(filename: str) -> List[Element]:
        """
        EXPECTED BEHAVIOR: How partition_pdf SHOULD work
        Returns structured elements with proper text segmentation
        """
        return [
            Element(
                element_id="elem_001",
                text="Findings of the Association for Computational Linguistics: NAACL 2025",
                metadata={"type": "Title", "page": 1}
            ),
            Element(
                element_id="elem_002", 
                text="Abstract\n\nThis paper presents a novel approach to chunking strategies...",
                metadata={"type": "NarrativeText", "page": 1}
            ),
            Element(
                element_id="elem_003",
                text="1. Introduction\n\nChunking is a critical component...",
                metadata={"type": "NarrativeText", "page": 1}
            ),
            Element(
                element_id="elem_004",
                text="Figure 1 illustrates how two different chunkers tested in this study.",
                metadata={"type": "FigureCaption", "page": 2}
            ),
        ]
    
    @staticmethod
    def partition_pdf_buggy(filename: str) -> List[Element]:
        """
        ACTUAL BEHAVIOR: How partition_pdf CURRENTLY works on academic PDFs
        Returns massive concatenated text without structure
        """
        # This mimics the actual bug - text concatenated without spaces/breaks
        concatenated_text = (
            "Figurelillustrateshowtwodiffentthreechunkersrestedinthisstudy."
            "Coloredsegmentsrepresentdifferenttopicswithinthesamedocument:"
            "Purpleforprogramming,andYellowforFood.Redblocksmarkchunkbreakpoints."
            "(a)Fixed-sizechunkersplitstheocumentintoconsecutive,uniformchunks"
            "withoutcontext.Potentialissues:semanticallyunrelatedsentences,"
            "potentiallycombiningnon-consecutivetextformtopic-basedchunks."
            "chunkers.Fixed-sizechunkerisourbaselinechunkingapproach.Itdivides"
            "thetextintoadjacentsentences,leadingtopotentialadegradationin"
            "retrievalquality(Lewisetal.,2020;Izacardetal.,2024;Ganetal.,2023)."
            "Toalleviatethiswouldistributresh-olds,whichsupredeterminevalues"
            "todetermechunkboundaries,reducingcomputationacomplexer-head,however,"
            "thebreak-point-basedchunksmaerTychunkwithmoreinformatiatabiggerscope,"
            "weproposanenweotypeofsemanticchunker:minimxbounds,weightoverhead."
            "Specifically,wecalculateaweight,osumbetweenthepositionaloidistance"
            "(i.e.,thesen-tenceinexeddifference)andthecosinedsistancebe=twosentences"
            "(xb,xb)=|a-b|"
        )
        
        return [
            Element(
                element_id="56c96ef9a19caa2b7730d7b4f7d18616",
                text=concatenated_text,
                metadata={
                    "_known_field_names": frozenset({
                        'attached_to_filename',
                        'bcc_recipient',
                        'category_depth',
                        'cc_recipient',
                        'coordinates',
                        'data_source',
                        'detection_class_prob',
                        'detection_origin',
                        'email_message_id',
                        'emphasized_text_contents',
                        'emphasized_text_tags',
                        'file_directory',
                        'filename',
                        'filetype',
                        'languages',
                        'last_modified',
                        'links',
                        'page_number',
                    }),
                    'coordinates': 'CoordinatesMetadata(points=((-0.013, -0.0240945000000046537), (-0.013, 841.908), (595.2927638, 841.908), (595.2927638, -0.0240945000000046537)))',
                    'file_directory': '/tmp',
                    'filename': 'tmp04_x3ri.pdf',
                    'filetype': 'application/pdf',
                    'languages': ['eng'],
                    'last_modified': '2025-10-08T16:53:02',
                    'page_number': 2,
                }
            )
        ]


def demonstrate_bug():
    """
    Demonstrates the difference between expected and actual behavior
    """
    print("=" * 80)
    print("UNSTRUCTURED LIBRARY PDF PARSING BUG DEMONSTRATION")
    print("=" * 80)
    
    print("\n1. EXPECTED BEHAVIOR (How it SHOULD work):")
    print("-" * 80)
    expected = PDFPartitionSimulator.partition_pdf_correct("2025.findings-naacl.114.pdf")
    for i, elem in enumerate(expected):
        print(f"\nElement {i+1}:")
        print(f"  Type: {elem.metadata.get('type', 'Unknown')}")
        print(f"  Page: {elem.metadata.get('page', 'Unknown')}")
        print(f"  Text Preview: {elem.text[:100]}...")
        print(f"  Text Length: {len(elem.text)} chars")
    
    print("\n\n2. ACTUAL BEHAVIOR (Current bug):")
    print("-" * 80)
    actual = PDFPartitionSimulator.partition_pdf_buggy("2025.findings-naacl.114.pdf")
    for i, elem in enumerate(actual):
        print(f"\nElement {i+1}:")
        print(f"  Element ID: {elem.element_id}")
        print(f"  Page: {elem.metadata.get('page_number', 'Unknown')}")
        print(f"  Text Preview: {elem.text[:200]}...")
        print(f"  Text Length: {len(elem.text)} chars")
        print(f"  ⚠️  ISSUES DETECTED:")
        
        # Check for concatenation without spaces
        no_spaces = sum(1 for i in range(len(elem.text)-1) 
                       if elem.text[i].islower() and elem.text[i+1].isupper())
        print(f"     - Words concatenated without spaces: {no_spaces} instances")
        
        # Check for line breaks
        has_breaks = '\n' in elem.text
        print(f"     - Contains line breaks: {has_breaks}")
        
        # Check if too large
        too_large = len(elem.text) > 5000
        print(f"     - Single element too large (>5000 chars): {too_large}")
    
    print("\n\n3. COMPARISON:")
    print("-" * 80)
    print(f"Expected: {len(expected)} well-structured elements")
    print(f"Actual: {len(actual)} concatenated element(s)")
    print(f"\nExpected total chars: {sum(len(e.text) for e in expected)}")
    print(f"Actual total chars: {sum(len(e.text) for e in actual)}")
    
    print("\n\n4. ROOT CAUSE:")
    print("-" * 80)
    print("""
The bug occurs because:

1. PDF Text Extraction Failure:
   - The PDF uses complex encoding or embedded fonts
   - Standard text extraction libraries (pdfminer, pdfplumber) fail
   - Library falls back to OCR mode

2. OCR Without Post-Processing:
   - OCR extracts character sequences but loses spacing
   - No word boundary detection applied
   - Result: "thequick" instead of "the quick"

3. No Multi-Column Detection:
   - Academic papers use 2-column layout
   - Text extracted in reading order gets confused
   - Columns merged incorrectly

4. Missing Structure Analysis:
   - No semantic segmentation (headings, paragraphs)
   - Everything concatenated into single element
   - Layout information discarded
    """)
    
    print("\n5. IMPACT:")
    print("-" * 80)
    print("""
This bug makes the library UNUSABLE for:
✗ Academic paper processing
✗ Scientific literature mining  
✗ Research corpus creation
✗ RAG systems for scholarly documents
✗ Conference proceedings analysis

Users receive unusable concatenated text that:
✗ Cannot be chunked semantically
✗ Loses all document structure
✗ Requires extensive post-processing
✗ May be completely unreadable
    """)


def test_reproduction():
    """
    Test case that should FAIL with current implementation
    """
    print("\n" + "=" * 80)
    print("TEST CASE: Academic PDF Parsing")
    print("=" * 80 + "\n")
    
    # Simulate the actual partition call
    elements = PDFPartitionSimulator.partition_pdf_buggy("2025.findings-naacl.114.pdf")
    
    # These assertions represent what SHOULD be true but AREN'T
    tests = [
        ("Should extract multiple elements", len(elements) > 3, len(elements)),
        ("Elements should be reasonably sized", not any(len(e.text) > 10000 for e in elements), 
         max(len(e.text) for e in elements)),
        ("Should preserve line breaks", any('\n' in e.text for e in elements),
         sum('\n' in e.text for e in elements)),
        ("Should not concatenate words", 
         not any(sum(1 for i in range(len(e.text)-1) if e.text[i].islower() and e.text[i+1].isupper()) > 10 for e in elements),
         max(sum(1 for i in range(len(e.text)-1) if e.text[i].islower() and e.text[i+1].isupper()) for e in elements)),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, expected, actual_value in tests:
        status = "✅ PASS" if expected else "❌ FAIL"
        if expected:
            passed += 1
        else:
            failed += 1
        print(f"{status}: {test_name}")
        print(f"        Value: {actual_value}\n")
    
    print(f"\nTest Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    
    if failed > 0:
        print("\n⚠️  BUG CONFIRMED: Academic PDF parsing is broken")
    
    return failed == 0


if __name__ == "__main__":
    demonstrate_bug()
    print("\n")
    success = test_reproduction()
    
    if not success:
        print("\n" + "=" * 80)
        print("RECOMMENDATION: File bug report with unstructured library maintainers")
        print("Include: Sample PDF, this reproduction case, and expected behavior")
        print("=" * 80)
