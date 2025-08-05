#!/usr/bin/env python3
"""
Debug Text Cleaning

Check what happens to Q&A markers during text processing.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def debug_text_cleaning():
    """Debug the text cleaning process"""
    
    print("🔍 Debugging Text Cleaning Process")
    print("=" * 70)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Get raw text
        raw_text, total_pages = processor.extract_pdf_text(str(q4_file))
        print(f"📄 Raw text: {len(raw_text):,} chars")
        
        # Check Q&A markers in raw text
        qa_markers = [
            'Thank you for the question',
            'Q&A Session', 
            'Question-and-Answer Session',
            'Our next question comes from',
            'Questions & Answers'
        ]
        
        print(f"\n🔍 Q&A MARKERS IN RAW TEXT:")
        for marker in qa_markers:
            pos = raw_text.find(marker)
            if pos != -1:
                print(f"  ✅ Found '{marker}' at position {pos}")
                # Show context around the marker
                context_start = max(0, pos - 200)
                context_end = min(len(raw_text), pos + 300)
                context = raw_text[context_start:context_end]
                print(f"     Context: ...{context.replace(chr(10), ' ')}...")
            else:
                print(f"  ❌ '{marker}' not found")
        
        # Now test the new parsing logic step by step
        print(f"\n🔧 TESTING NEW PARSING LOGIC:")
        
        # Step 1: Remove page markers
        clean_text = raw_text
        print(f"  Original length: {len(clean_text):,}")
        
        marker_count = 0
        while '=== PAGE ' in clean_text:
            start = clean_text.find('=== PAGE ')
            end = clean_text.find(' ===', start)
            if end != -1:
                removed = clean_text[start:end + 4]
                clean_text = clean_text[:start] + clean_text[end + 4:]
                marker_count += 1
            else:
                break
        
        print(f"  After page marker removal: {len(clean_text):,} chars ({marker_count} markers removed)")
        
        # Step 2: Check Q&A markers in cleaned text
        print(f"\n🔍 Q&A MARKERS IN CLEANED TEXT:")
        qa_positions = {}
        for marker in qa_markers:
            pos = clean_text.find(marker)
            if pos != -1:
                qa_positions[marker] = pos
                print(f"  ✅ Found '{marker}' at position {pos}")
            else:
                print(f"  ❌ '{marker}' not found")
        
        # Step 3: Find earliest Q&A marker
        if qa_positions:
            earliest_marker = min(qa_positions.keys(), key=lambda k: qa_positions[k])
            earliest_pos = qa_positions[earliest_marker]
            print(f"\n🎯 EARLIEST Q&A MARKER: '{earliest_marker}' at position {earliest_pos}")
            
            # Split at Q&A boundary
            pre_qa_text = clean_text[:earliest_pos].strip()
            qa_text = clean_text[earliest_pos:].strip()
            
            print(f"  Pre-Q&A text: {len(pre_qa_text):,} chars")
            print(f"  Q&A text: {len(qa_text):,} chars")
            
            print(f"\n📝 Q&A TEXT PREVIEW (first 500 chars):")
            print(qa_text[:500])
        else:
            print(f"\n❌ NO Q&A MARKERS FOUND IN CLEANED TEXT!")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_text_cleaning()