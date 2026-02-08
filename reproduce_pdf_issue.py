#!/usr/bin/env python3
"""
Reproduction script for unstructured PDF parsing issue.
Demonstrates the problem with academic papers not parsing correctly.
"""

import sys
import os
from pathlib import Path

def install_unstructured():
    """Install unstructured library and its dependencies"""
    print("Installing unstructured library...")
    import subprocess
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", 
        "unstructured[pdf]",
        "unstructured[all-docs]"
    ])

def test_pdf_parsing():
    """Test PDF parsing with the uploaded academic paper"""
    try:
        from unstructured.partition.auto import partition
        from unstructured.partition.pdf import partition_pdf
        
        pdf_path = "/vercel/sandbox/uploads/2025.findings-naacl.114.pdf"
        
        if not os.path.exists(pdf_path):
            print(f"Error: PDF file not found at {pdf_path}")
            return False
            
        print(f"Testing PDF parsing with: {pdf_path}")
        print("=" * 60)
        
        # Test with auto partition
        print("1. Testing with partition() (auto detection):")
        try:
            elements_auto = partition(filename=pdf_path)
            print(f"   Auto partition found {len(elements_auto)} elements")
            for i, element in enumerate(elements_auto[:5]):  # Show first 5 elements
                print(f"   Element {i+1}: {type(element).__name__} - {str(element)[:100]}...")
        except Exception as e:
            print(f"   Auto partition failed: {e}")
        
        print("\n" + "-" * 40 + "\n")
        
        # Test with explicit PDF partition
        print("2. Testing with partition_pdf():")
        try:
            elements_pdf = partition_pdf(filename=pdf_path)
            print(f"   PDF partition found {len(elements_pdf)} elements")
            for i, element in enumerate(elements_pdf[:5]):  # Show first 5 elements
                print(f"   Element {i+1}: {type(element).__name__} - {str(element)[:100]}...")
        except Exception as e:
            print(f"   PDF partition failed: {e}")
            
        print("\n" + "-" * 40 + "\n")
        
        # Test with different strategies
        print("3. Testing with different strategies:")
        strategies = ["hi_res", "fast", "ocr_only"]
        
        for strategy in strategies:
            print(f"   Strategy: {strategy}")
            try:
                elements = partition_pdf(filename=pdf_path, strategy=strategy)
                print(f"     Found {len(elements)} elements")
                if elements:
                    print(f"     First element: {str(elements[0])[:100]}...")
            except Exception as e:
                print(f"     Failed: {e}")
            print()
        
        return True
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please install unstructured library first.")
        return False

def main():
    """Main function"""
    print("Unstructured PDF Parsing Issue Reproduction")
    print("=" * 60)
    
    # Install unstructured if needed
    try:
        import unstructured
        print("unstructured library is installed")
    except ImportError:
        install_unstructured()
    
    # Test PDF parsing
    success = test_pdf_parsing()
    
    if success:
        print("\n" + "=" * 60)
        print("Test completed. Check the output above for parsing results.")
        print("If you see empty elements or parsing errors, the issue is reproduced.")
    else:
        print("Test failed due to import or file issues.")
        sys.exit(1)

if __name__ == "__main__":
    main()