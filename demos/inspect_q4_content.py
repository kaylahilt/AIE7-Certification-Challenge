#!/usr/bin/env python3
"""
Inspect Q4 2024 Content

Check what sections and content are in the Q4 2024 transcript.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def inspect_q4_content():
    """Inspect the Q4 2024 transcript content structure"""
    
    print("🔍 Inspecting Q4 2024 Transcript Content")
    print("=" * 60)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        if not q4_file.exists():
            print("❌ Q4 2024 transcript not found")
            return
            
        # Extract raw text
        print("📄 Extracting raw PDF text...")
        raw_text, total_pages = processor.extract_pdf_text(str(q4_file))
        
        # Parse sections
        print("📊 Parsing sections...")
        sections = processor.parse_transcript_sections(raw_text)
        
        print(f"\n📈 Document Stats:")
        print(f"  Total Pages: {total_pages}")
        print(f"  Raw Text Length: {len(raw_text):,} characters")
        
        print(f"\n📋 Section Breakdown:")
        for section_name, content in sections.items():
            print(f"  {section_name}: {len(content):,} characters")
        
        # Show first 500 chars of executive summary
        print(f"\n🔍 Executive Summary (first 500 chars):")
        print("=" * 60)
        exec_summary = sections.get('executive_summary', '')
        print(exec_summary[:500])
        print("..." if len(exec_summary) > 500 else "")
        
        # Show first 500 chars of prepared remarks
        print(f"\n🎤 Prepared Remarks (first 500 chars):")
        print("=" * 60)
        prepared_remarks = sections.get('prepared_remarks', '')
        print(prepared_remarks[:500])
        print("..." if len(prepared_remarks) > 500 else "")
        
        # Check if this is actually a summary document
        print(f"\n🚨 Document Type Analysis:")
        if "(Edited version)" in exec_summary:
            print("  ⚠️  DETECTED: This appears to be a SUMMARY document, not raw transcript!")
            print("  ⚠️  Contains: '(Edited version)' indicating processed content")
        
        if "Summary NEW" in exec_summary:
            print("  ⚠️  DETECTED: Contains 'Summary NEW' - this is preprocessed!")
            
        if "Positives Negatives Outlook" in exec_summary:
            print("  ⚠️  DETECTED: Contains analytical framework - not raw transcript!")
            
        # Look for actual transcript markers
        if "Good afternoon" in prepared_remarks or "Thank you" in prepared_remarks:
            print("  ✅ FOUND: Actual transcript content in prepared remarks")
        else:
            print("  ❌ MISSING: No typical transcript opening found")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    inspect_q4_content()