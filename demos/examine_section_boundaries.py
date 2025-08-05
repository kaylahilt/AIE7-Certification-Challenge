#!/usr/bin/env python3
"""
Examine Section Boundaries

Check if section parsing is correctly identifying prepared remarks vs Q&A.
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

def examine_section_boundaries():
    """Examine section boundaries to identify misclassification"""
    
    print("🔍 Examining Section Boundaries")
    print("=" * 60)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Get sections
        raw_text, total_pages = processor.extract_pdf_text(str(q4_file))
        sections = processor.parse_transcript_sections(raw_text)
        
        # Examine each section in detail
        print("🎭 PREPARED REMARKS SECTION (first 800 chars):")
        print("=" * 60)
        prepared_remarks = sections.get('prepared_remarks', '')
        print(prepared_remarks[:800])
        print("\n" + "=" * 60)
        
        print("\n❓ Q&A SECTION (first 800 chars):")
        print("=" * 60)
        qa_section = sections.get('qa_section', '')
        print(qa_section[:800])
        print("\n" + "=" * 60)
        
        # Look for actual presentation markers in both sections
        print("\n🔍 CONTENT ANALYSIS:")
        
        # Check for presentation markers in prepared remarks
        presentation_markers = ['good afternoon', 'welcome', 'operator', 'thank you', 'presentation']
        prepared_has_presentation = any(marker in prepared_remarks.lower() for marker in presentation_markers)
        print(f"  Prepared Remarks has presentation markers: {prepared_has_presentation}")
        
        # Check for Q&A markers in Q&A section  
        qa_markers = ['question', 'our next question', 'analyst', 'thank you for the question']
        qa_has_questions = any(marker in qa_section.lower() for marker in qa_markers)
        print(f"  Q&A Section has question markers: {qa_has_questions}")
        
        # Check if prepared remarks looks like participant list
        participant_markers = ['research division', 'securities', 'jpmorgan', 'morgan stanley']
        prepared_is_participants = any(marker in prepared_remarks.lower() for marker in participant_markers)
        print(f"  Prepared Remarks looks like participant list: {prepared_is_participants}")
        
        # Check if Q&A looks like prepared remarks
        business_markers = ['million', 'expenses', 'increase', 'basis', 'quarter']
        qa_is_business = any(marker in qa_section.lower() for marker in business_markers)
        print(f"  Q&A Section has business content: {qa_is_business}")
        
        print(f"\n🚨 DIAGNOSIS:")
        if prepared_is_participants and qa_is_business:
            print("  ❌ SECTION MISCLASSIFICATION DETECTED!")
            print("     - 'Prepared Remarks' contains participant list (should be in participants)")
            print("     - 'Q&A Section' contains business discussion (might be actual prepared remarks)")
            print("     - Section boundaries are incorrectly identified")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    examine_section_boundaries()