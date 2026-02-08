
# Bug Reproduction - Minimal Test Case
# File: test_academic_pdf_parsing.py

from unstructured.partition.pdf import partition_pdf
import os

def test_academic_pdf_parsing():
    """
    Reproduces the bug where academic PDFs fail to parse correctly
    """
    
    # Test with academic PDF
    pdf_path = "2025.findings-naacl.114.pdf"
    
    print(f"Testing: {pdf_path}")
    print("-" * 80)
    
    # Partition the PDF
    elements = partition_pdf(filename=pdf_path)
    
    # Analyze results
    print(f"Elements extracted: {len(elements)}")
    
    for i, elem in enumerate(elements[:3]):  # Show first 3
        print(f"\nElement {i+1}:")
        print(f"  Type: {type(elem).__name__}")
        print(f"  Text length: {len(elem.text)} chars")
        print(f"  Text preview: {elem.text[:200]}...")
        print(f"  Metadata: {elem.metadata}")
    
    # Tests that SHOULD pass but DON'T
    print("\n" + "=" * 80)
    print("TEST RESULTS:")
    print("=" * 80)
    
    # Test 1: Should extract multiple elements
    test1 = len(elements) > 5
    print(f"✗ FAIL: Expected >5 elements, got {len(elements)}" if not test1 
          else f"✓ PASS: Extracted {len(elements)} elements")
    
    # Test 2: Should have reasonable element sizes
    large_elements = [e for e in elements if len(e.text) > 5000]
    test2 = len(large_elements) == 0
    print(f"✗ FAIL: Found {len(large_elements)} elements >5000 chars" if not test2
          else f"✓ PASS: All elements reasonably sized")
    
    # Test 3: Should preserve line breaks
    elements_with_breaks = [e for e in elements if '\n' in e.text]
    test3 = len(elements_with_breaks) > 0
    print(f"✗ FAIL: No line breaks preserved" if not test3
          else f"✓ PASS: Line breaks preserved in {len(elements_with_breaks)} elements")
    
    # Test 4: Should not concatenate words
    concatenated_words = sum(
        sum(1 for i in range(len(e.text)-1) 
            if e.text[i].islower() and e.text[i+1].isupper())
        for e in elements
    )
    test4 = concatenated_words < 10
    print(f"✗ FAIL: Found {concatenated_words} concatenated words" if not test4
          else f"✓ PASS: Minimal word concatenation")
    
    # Test 5: Should extract actual content
    all_text = ' '.join(e.text for e in elements)
    test5 = len(all_text) > 10000  # Academic paper should be >10k chars
    print(f"✗ FAIL: Only extracted {len(all_text)} chars (expected >10,000)" if not test5
          else f"✓ PASS: Extracted {len(all_text)} chars")
    
    tests_passed = sum([test1, test2, test3, test4, test5])
    print(f"\nOverall: {tests_passed}/5 tests passed")
    
    return tests_passed == 5

if __name__ == "__main__":
    success = test_academic_pdf_parsing()
    exit(0 if success else 1)
