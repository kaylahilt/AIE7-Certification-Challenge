#!/usr/bin/env python3
"""
Refresh Vector Database

Clear old data and re-index with new properly-chunked content.
"""

import os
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

def refresh_vector_database():
    """Clear and re-index with new chunking"""
    
    print("🔄 Refreshing Vector Database with New Chunks")
    print("=" * 50)
    
    try:
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        from src.schemas.core.transcript.vector_store import create_vector_store
        
        # Initialize components
        processor = TranscriptProcessor()
        vector_store = create_vector_store(collection_name="test_integration")
        
        print("🗑️  Clearing old vector database...")
        vector_store.clear_collection()
        
        # Find Q4 2024 transcript (our newly processed one)
        transcripts_dir = project_root / "data/raw"
        q4_transcript = transcripts_dir / "20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf"
        
        if not q4_transcript.exists():
            print("❌ Q4 2024 transcript not found")
            return
            
        print(f"📄 Processing Q4 2024 transcript with new chunking...")
        result = processor.process_srpt_pdf_transcript(str(q4_transcript))
        chunks = result['chunks']
        
        print(f"✅ Created {len(chunks)} new chunks:")
        for i, chunk in enumerate(chunks[:5], 1):
            print(f"  {i}. {chunk.section_type} | {len(chunk.text)} chars | {chunk.speaker}")
            if chunk.topic_analysis:
                topics = chunk.topic_analysis[0]
                print(f"     Topics: {topics.get('primary_category')} -> {', '.join(topics.get('specific_topics', [])[:2])}")
        
        print(f"\n🔮 Adding {len(chunks)} chunks to vector database...")
        doc_ids = vector_store.add_transcript_chunks(chunks)
        print(f"✅ Successfully indexed {len(doc_ids)} chunks")
        
        # Show final stats
        stats = vector_store.get_collection_stats()
        print(f"\n📊 Updated Database Stats:")
        print(f"  Total vectors: {stats.get('total_points', 0)}")
        print(f"  Vector dimensions: {stats.get('vector_size', 0)}")
        
        print(f"\n🎉 Vector database refreshed successfully!")
        print("Ready to test improved search results!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    refresh_vector_database()