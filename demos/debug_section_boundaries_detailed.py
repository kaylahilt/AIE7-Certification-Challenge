#!/usr/bin/env python3
"""
Debug Section Boundaries in Detail

Investigate why Q&A is empty and why we're missing most prepared remarks content.
"""

import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def debug_section_boundaries_detailed():
    """Debug section parsing in detail"""
    
    print("🔍 Detailed Section Boundary Analysis")
    print("=" * 70)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Get raw text first
        raw_text, total_pages = processor.extract_pdf_text(str(q4_file))
        print(f"📄 Raw PDF: {len(raw_text):,} chars across {total_pages} pages")
        
        # Parse sections
        sections = processor.parse_transcript_sections(raw_text)
        
        print(f"\n📊 SECTION BREAKDOWN:")
        for name, content in sections.items():
            print(f"  {name}: {len(content):,} chars")
        
        # Show actual section content boundaries
        print(f"\n🔍 ACTUAL SECTION CONTENT:")
        
        print(f"\n1️⃣ PREPARED REMARKS (first 1000 chars):")
        print("-" * 50)
        prepared = sections['prepared_remarks']
        print(prepared[:1000])
        print("-" * 50)
        
        print(f"\n2️⃣ PREPARED REMARKS (last 1000 chars):")
        print("-" * 50)  
        print(prepared[-1000:] if len(prepared) > 1000 else prepared)
        print("-" * 50)
        
        print(f"\n3️⃣ Q&A SECTION:")
        print("-" * 50)
        qa = sections['qa_section']
        if qa:
            print(f"Length: {len(qa)} chars")
            print(qa[:1000])
        else:
            print("❌ COMPLETELY EMPTY!")
            
            # Let's manually search for Q&A markers in raw text
            print(f"\n🔍 SEARCHING FOR Q&A MARKERS IN RAW TEXT:")
            qa_markers = [
                'Question-and-Answer Session',
                'Our next question comes from',
                'Thank you for the question',
                'Q&A Session',
                'questions and answers'
            ]
            
            for marker in qa_markers:
                if marker.lower() in raw_text.lower():
                    pos = raw_text.lower().find(marker.lower())
                    print(f"  ✅ Found '{marker}' at position {pos}")
                    context = raw_text[max(0, pos-100):pos+500]
                    print(f"     Context: ...{context}...")
                else:
                    print(f"  ❌ '{marker}' not found")
        
        print("-" * 50)
        
        # Check if prepared remarks contains what should be Q&A
        print(f"\n🔍 CHECKING IF PREPARED REMARKS CONTAINS Q&A CONTENT:")
        if 'question' in prepared.lower():
            print("  ⚠️  'question' found in prepared remarks - possible misclassification")
        if 'analyst' in prepared.lower():
            print("  ⚠️  'analyst' found in prepared remarks - possible misclassification")
        if '$' in prepared and 'million' in prepared:
            print("  ✅ Financial content found in prepared remarks")
            
        # Look for CEO content
        if 'Doug' in prepared or 'Ingram' in prepared:
            print("  ✅ Doug Ingram content found in prepared remarks")
        else:
            print("  ❌ No Doug Ingram content found - missing CEO presentation")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_section_boundaries_detailed()