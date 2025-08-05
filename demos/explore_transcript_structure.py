#!/usr/bin/env python3
"""
Explore Transcript Structure

Look for any section markers or content patterns in the transcript.
"""

import sys
from pathlib import Path

# Add project root to path  
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def explore_transcript_structure():
    """Explore the actual structure of this transcript"""
    
    print("🔍 Exploring Transcript Structure") 
    print("=" * 70)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Get raw text
        raw_text, total_pages = processor.extract_pdf_text(str(q4_file))
        print(f"📄 Document: {q4_file.name}")
        print(f"📊 Stats: {len(raw_text):,} chars, {total_pages} pages")
        
        # Look for any potential section markers
        potential_markers = [
            'Question', 'question', 'Q:', 'A:',
            'Analyst', 'analyst', 'ANALYST',
            'Operator', 'OPERATOR',
            'Thank you', 'THANK YOU',
            'Next question', 'NEXT QUESTION',
            'Management', 'MANAGEMENT',
            'Executive', 'EXECUTIVE',
            'CEO', 'CFO', 'CTO',
            'Doug', 'Ingram', 'Ian', 'Estepan',
            'Conference', 'Call', 'Session',
            'Remarks', 'Presentation'
        ]
        
        print(f"\n🔍 SEARCHING FOR POTENTIAL SECTION MARKERS:")
        found_markers = {}
        
        for marker in potential_markers:
            count = raw_text.count(marker)
            if count > 0:
                # Find first occurrence
                pos = raw_text.find(marker)
                found_markers[marker] = (count, pos)
                print(f"  ✅ '{marker}': {count} times (first at pos {pos})")
        
        # Show the most common markers
        print(f"\n📊 TOP MARKERS BY FREQUENCY:")
        sorted_markers = sorted(found_markers.items(), key=lambda x: x[1][0], reverse=True)
        for marker, (count, pos) in sorted_markers[:10]:
            print(f"  {marker}: {count} occurrences")
        
        # Look at document structure by sampling every 10,000 characters
        print(f"\n📖 DOCUMENT STRUCTURE SAMPLE (every 10k chars):")
        sample_points = range(0, len(raw_text), 10000)
        
        for i, pos in enumerate(sample_points[:10]):  # First 10 samples
            sample = raw_text[pos:pos+200].replace('\n', ' ').strip()
            print(f"  {pos:,}: {sample}...")
        
        # Check if this might be an earnings summary rather than full transcript
        summary_indicators = [
            'Summary', 'SUMMARY', 'Edited version', 'EDITED',
            'Key points', 'KEY POINTS', 'Highlights', 'HIGHLIGHTS',
            'Bull case', 'Bear case', 'Outlook', 'OUTLOOK'
        ]
        
        print(f"\n🔍 CHECKING FOR SUMMARY DOCUMENT INDICATORS:")
        is_summary = False
        for indicator in summary_indicators:
            count = raw_text.count(indicator)
            if count > 0:
                pos = raw_text.find(indicator)
                print(f"  ⚠️  '{indicator}': {count} times (first at pos {pos})")
                is_summary = True
        
        if is_summary:
            print(f"\n🚨 LIKELY A SUMMARY DOCUMENT, NOT FULL TRANSCRIPT!")
            print(f"   This explains why there are no traditional Q&A markers.")
        else:
            print(f"\n✅ Appears to be a full transcript")
            
        # Show the very end of the document
        print(f"\n📝 DOCUMENT ENDING (last 1000 chars):")
        print(raw_text[-1000:])
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    explore_transcript_structure()