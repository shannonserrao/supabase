#!/usr/bin/env python3
"""
Alternative PDF parsing test using different strategies to identify the issue.
"""

import sys
import os
from pathlib import Path

def test_pdf_with_strategies():
    """Test PDF parsing with different strategies and backends"""
    
    # Mock pi_heif to bypass import error
    try:
        import pi_heif
    except ImportError:
        import sys
        class MockHeif:
            def register_heif_opener(self):
                pass
        sys.modules['pi_heif'] = MockHeif()
    
    # Set environment variables to avoid GUI dependencies
    os.environ['DISPLAY'] = ''
    
    pdf_path = "/vercel/sandbox/uploads/2025.findings-naacl.114.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found at {pdf_path}")
        return False
    
    print(f"Testing PDF parsing with: {pdf_path}")
    print("=" * 60)
    
    # Test 1: Try different strategies
    strategies = ["fast", "hi_res", "ocr_only"]
    
    for strategy in strategies:
        print(f"\n🔍 Testing strategy: {strategy}")
        try:
            from unstructured.partition.pdf import partition_pdf
            
            # Try with different parameters to avoid GUI dependencies
            elements = partition_pdf(
                filename=pdf_path,
                strategy=strategy,
                infer_table_structure=False,  # Skip table inference
                extract_images_in_pdf=False,    # Skip image extraction
                extract_element_boxes=False,    # Skip bounding boxes
                extract_tables=False,           # Skip tables
                pdf_processing_mode="textual"   # Use text-only processing
            )
            
            print(f"  ✅ Found {len(elements)} elements with {strategy} strategy")
            
            if len(elements) > 0:
                print(f"  📄 First element type: {type(elements[0]).__name__}")
                print(f"  📝 First element preview: {str(elements[0])[:200]}...")
                
                # Check element types
                element_types = {}
                for element in elements:
                    elem_type = type(element).__name__
                    element_types[elem_type] = element_types.get(elem_type, 0) + 1
                
                print(f"  📊 Element type distribution: {element_types}")
                return True
            else:
                print(f"  ❌ No elements found with {strategy} strategy")
                
        except Exception as e:
            print(f"  ❌ {strategy} strategy failed: {e}")
    
    # Test 2: Try direct pypdf parsing as fallback
    print(f"\n🔍 Testing direct pypdf parsing as fallback")
    try:
        import pypdf
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)
            text_content = ""
            
            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                if page_text.strip():
                    text_content += page_text + "\n"
            
            if text_content.strip():
                print(f"  ✅ Direct pypdf parsing extracted {len(text_content)} characters")
                print(f"  📝 Text preview: {text_content[:200]}...")
                return True
            else:
                print(f"  ❌ No text extracted with direct pypdf parsing")
                
    except Exception as e:
        print(f"  ❌ Direct pypdf parsing failed: {e}")
    
    # Test 3: Try pdfminer.six
    print(f"\n🔍 Testing pdfminer.six parsing")
    try:
        from pdfminer.high_level import extract_text
        
        text_content = extract_text(pdf_path)
        
        if text_content.strip():
            print(f"  ✅ pdfminer.six extracted {len(text_content)} characters")
            print(f"  📝 Text preview: {text_content[:200]}...")
            return True
        else:
            print(f"  ❌ No text extracted with pdfminer.six")
            
    except Exception as e:
        print(f"  ❌ pdfminer.six failed: {e}")
    
    return False

def analyze_pdf_structure():
    """Analyze the PDF file structure to understand why it might be failing"""
    pdf_path = "/vercel/sandbox/uploads/2025.findings-naacl.114.pdf"
    
    print(f"\n🔍 Analyzing PDF file structure")
    print("=" * 60)
    
    try:
        # Check file size
        file_size = os.path.getsize(pdf_path)
        print(f"📁 File size: {file_size:,} bytes")
        
        # Try to read PDF header
        with open(pdf_path, 'rb') as file:
            header = file.read(20)
            print(f"📋 File header: {header}")
        
        # Try pypdf analysis
        try:
            import pypdf
            with open(pdf_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                print(f"📄 Number of pages: {len(pdf_reader.pages)}")
                
                if pdf_reader.metadata:
                    print(f"📋 PDF metadata:")
                    for key, value in pdf_reader.metadata.items():
                        print(f"   {key}: {value}")
                
                # Check first page content
                first_page = pdf_reader.pages[0]
                if '/Contents' in first_page:
                    print("✅ First page has content stream")
                else:
                    print("❌ First page has no content stream")
                    
                # Check if it's image-based
                if '/XObject' in first_page:
                    print("🖼️  PDF contains XObjects (possibly images)")
                    
        except Exception as e:
            print(f"❌ PDF analysis failed: {e}")
            
    except Exception as e:
        print(f"❌ File structure analysis failed: {e}")

def main():
    """Main function"""
    print("Comprehensive PDF Parsing Analysis")
    print("=" * 60)
    
    # First analyze the PDF structure
    analyze_pdf_structure()
    
    # Then test different parsing strategies
    success = test_pdf_with_strategies()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Some parsing strategies worked - issue may be strategy-specific")
    else:
        print("🐛 CRITICAL ISSUE: All PDF parsing strategies failed")
        print("This confirms the reported bug with academic paper parsing")
    
    print("\n🔧 RECOMMENDATIONS:")
    print("1. The issue appears to be related to missing GUI dependencies (libxcb)")
    print("2. Academic papers often use complex layouts that require specific strategies")
    print("3. Try using 'fast' strategy for text-based papers")
    print("4. Consider preprocessing PDFs to ensure they're text-based")
    print("5. For image-based papers, ensure OCR dependencies are installed")

if __name__ == "__main__":
    main()