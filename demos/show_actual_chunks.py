#!/usr/bin/env python3
"""
Show Actual Chunks

Display the actual processed chunks to verify content quality and coverage.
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

def show_actual_chunks():
    """Show the actual processed chunks"""
    
    print("🔍 Showing Actual Processed Chunks")
    print("=" * 70)
    
    try:
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        
        processor = TranscriptProcessor()
        q4_file = project_root / "data/raw/20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        # Process the transcript
        result = processor.process_srpt_pdf_transcript(str(q4_file))
        chunks = result['chunks']
        sections = result['raw_sections']
        
        print(f"📊 PROCESSING SUMMARY:")
        print(f"  Total chunks created: {len(chunks)}")
        print(f"  Executive summary: {len(sections['executive_summary']):,} chars ({'SKIPPED - preprocessed' if len(sections['executive_summary']) > 0 else 'empty'})")
        print(f"  Prepared remarks: {len(sections['prepared_remarks']):,} chars")
        print(f"  Q&A section: {len(sections['qa_section']):,} chars")
        print(f"  Participants: {len(sections['participants']):,} chars")
        
        total_chunk_chars = sum(len(chunk.text) for chunk in chunks)
        print(f"  Total chunk characters: {total_chunk_chars:,} chars")
        print(f"  Coverage: {total_chunk_chars / (len(sections['prepared_remarks']) + len(sections['qa_section'])) * 100:.1f}% of raw content")
        
        print(f"\n🔍 DETAILED CHUNK ANALYSIS:")
        print("=" * 70)
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n📋 CHUNK {i}: {chunk.section_type}")
            print(f"  ID: {chunk.chunk_id}")
            print(f"  Speaker: {chunk.speaker}")
            print(f"  Length: {len(chunk.text)} characters")
            
            if chunk.topic_analysis:
                topic = chunk.topic_analysis[0]
                print(f"  🎯 Topics: {topic.get('primary_category')} -> {', '.join(topic.get('specific_topics', [])[:3])}")
                print(f"  📈 Relevance: {topic.get('relevance_score', 0):.2f}")
            
            print(f"  📝 CONTENT:")
            print(f"     {chunk.text}")
            print("-" * 50)
        
        # Check why Q&A section might be empty
        qa_content = sections.get('qa_section', '').strip()
        if not qa_content:
            print(f"\n🚨 Q&A SECTION ANALYSIS:")
            print(f"  ❌ Q&A section is EMPTY!")
            print(f"  🔍 This suggests section parsing issues")
            
            # Show raw section boundaries
            print(f"\n📄 RAW SECTION BOUNDARIES:")
            for name, content in sections.items():
                preview = content[:200].replace('\n', ' ') if content else "EMPTY"
                print(f"  {name}: {preview}...")
        else:
            print(f"\n✅ Q&A section has content ({len(qa_content):,} chars)")
            print(f"  Preview: {qa_content[:200]}...")
            print(f"  ⚠️  But no Q&A chunks were created - check chunking logic")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    show_actual_chunks()