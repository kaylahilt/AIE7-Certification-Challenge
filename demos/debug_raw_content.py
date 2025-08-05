#!/usr/bin/env python3
"""
Debug Raw Content Processing

Check why prepared remarks and Q&A aren't being chunked.
"""

import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file from parent directory")
except ImportError:
    print("⚠️  python-dotenv not available")

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def debug_raw_content():
    """Debug the raw content processing"""
    
    print("🔍 Debugging Raw Content Processing")
    print("=" * 60)
    
    try:
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        
        processor = TranscriptProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Get the sections
        raw_text, total_pages = processor.pdf_processor.extract_pdf_text(str(q4_file))
        sections = processor.pdf_processor.parse_transcript_sections(raw_text)
        
        print(f"📊 Section Analysis:")
        for name, content in sections.items():
            print(f"  {name}: {len(content):,} chars")
            if content.strip():
                print(f"    First 200 chars: {content[:200]}")
            else:
                print(f"    ❌ EMPTY SECTION")
            print()
        
        # Test prepared remarks chunking specifically
        prepared_remarks = sections.get('prepared_remarks', '').strip()
        if prepared_remarks:
            print(f"🎤 Testing Prepared Remarks Chunking:")
            print(f"   Length: {len(prepared_remarks):,} characters")
            print(f"   First 300 chars: {prepared_remarks[:300]}")
            
            # Test if it passes substantive content filter
            from src.schemas.core.transcript.chunking_strategies import IntelligentTranscriptChunker
            chunker = IntelligentTranscriptChunker()
            
            # Test the substantive content filter
            is_substantive = chunker._is_substantive_content(prepared_remarks[:1000])
            print(f"   Passes substantive filter: {is_substantive}")
            
        # Test Q&A section
        qa_section = sections.get('qa_section', '').strip()
        if qa_section:
            print(f"\n❓ Testing Q&A Section:")
            print(f"   Length: {len(qa_section):,} characters")  
            print(f"   First 300 chars: {qa_section[:300]}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_raw_content()