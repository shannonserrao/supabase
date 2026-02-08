#!/usr/bin/env python3
"""
Simple PDF parsing test without problematic dependencies.
"""

import sys
import os
from pathlib import Path

def test_simple_pdf_parsing():
    """Test basic PDF parsing with the uploaded academic paper"""
    try:
        # Try to import without pi_heif dependency
        import pi_heif
    except ImportError:
        # Mock the module to bypass the import error
        import sys
        class MockHeif:
            def register_heif_opener(self):
                pass
        sys.modules['pi_heif'] = MockHeif()
    
    try:
        from unstructured.partition.auto import partition
        
        pdf_path = "/vercel/sandbox/uploads/2025.findings-naacl.114.pdf"
        
        if not os.path.exists(pdf_path):
            print(f"Error: PDF file not found at {pdf_path}")
            return False
            
        print(f"Testing PDF parsing with: {pdf_path}")
        print("=" * 60)
        
        # Test with auto partition
        print("Testing with partition() (auto detection):")
        try:
            elements = partition(filename=pdf_path)
            print(f"Found {len(elements)} elements")
            
            if len(elements) == 0:
                print("❌ ISSUE REPRODUCED: No elements found!")
                print("This demonstrates the bug with academic paper parsing.")
                return True
            else:
                print("✅ Elements found successfully")
                for i, element in enumerate(elements[:3]):  # Show first 3 elements
                    print(f"  Element {i+1}: {type(element).__name__}")
                    print(f"    Content: {str(element)[:150]}...")
                return False
                
        except Exception as e:
            print(f"❌ Parsing failed with error: {e}")
            return True
        
    except Exception as e:
        print(f"Import error: {e}")
        return False

def main():
    """Main function"""
    print("Simple PDF Parsing Test")
    print("=" * 60)
    
    issue_reproduced = test_simple_pdf_parsing()
    
    if issue_reproduced:
        print("\n" + "=" * 60)
        print("🐛 ISSUE CONFIRMED: Academic PDF parsing is not working correctly")
        print("The unstructured library failed to extract content from the PDF.")
    else:
        print("\n" + "=" * 60)
        print("✅ PDF parsing appears to be working normally")

if __name__ == "__main__":
    main()