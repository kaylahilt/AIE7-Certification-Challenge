#!/usr/bin/env python3
"""
Test the simplified transcript processor with OpenAI API
"""

import os
import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    # Load from parent directory since we're in demos/
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file from parent directory")
except ImportError:
    print("⚠️  python-dotenv not available, trying environment variables directly...")

# Add project root to path for proper imports  
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_transcript_processing():
    """Test with OpenAI API to see actual chunks"""
    
    # Check for API key
    has_api_key = bool(os.getenv('OPENAI_API_KEY'))
    if not has_api_key:
        print("⚠️  OPENAI_API_KEY not set. Running with fallback behavior...")
        print("   Set OPENAI_API_KEY to see full LLM-powered topic analysis.")
    else:
        print("✅ OPENAI_API_KEY detected. Running full LLM analysis...")
    
    print("🧬 Testing Simplified Transcript Processor with OpenAI")
    print("=" * 60)
    
    try:
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        
        processor = TranscriptProcessor()
        
        # Find first available transcript
        transcripts_dir = project_root / "data/raw"
        pdf_files = list(transcripts_dir.glob("*.pdf"))
        
        if not pdf_files:
            print("❌ No PDF transcripts found in data/raw/")
            return False
        
        # Process first transcript
        sample_transcript = str(pdf_files[0])
        print(f"📄 Processing: {Path(sample_transcript).name}")
        
        result = processor.process_srpt_pdf_transcript(sample_transcript)
        
        # Show results
        metadata = result['metadata']
        chunks = result['chunks']
        
        print(f"\n✅ Processing Results:")
        print(f"  Document ID: {metadata.document_id}")
        print(f"  Date: {metadata.date.strftime('%Y-%m-%d')}")
        print(f"  Call Type: {metadata.call_type}")
        print(f"  Quarter: {metadata.quarter}")
        print(f"  Total Pages: {metadata.total_pages}")
        print(f"  Total Chunks: {metadata.total_chunks}")
        
        # Show chunk analysis
        section_stats = {}
        category_stats = {}
        
        for chunk in chunks:
            section = chunk.section_type
            section_stats[section] = section_stats.get(section, 0) + 1
            
            # Analyze topic categories
            for analysis in chunk.topic_analysis:
                category = analysis.get('primary_category', 'unknown')
                category_stats[category] = category_stats.get(category, 0) + 1
        
        print(f"\n📊 Content Analysis:")
        print(f"  Section Breakdown:")
        for section, count in sorted(section_stats.items()):
            print(f"    {section}: {count} chunks")
        
        print(f"\n  Biotech Categories:")
        top_categories = sorted(category_stats.items(), key=lambda x: x[1], reverse=True)
        for category, count in top_categories:
            print(f"    {category}: {count} chunks")
        
        # Show detailed chunks
        print(f"\n🔍 DETAILED CHUNK ANALYSIS:")
        print("=" * 60)
        
        for i, chunk in enumerate(chunks[:5]):  # Show first 5 chunks
            print(f"\n📋 CHUNK {i+1}: {chunk.section_type}")
            print(f"  ID: {chunk.chunk_id}")
            print(f"  Speaker: {chunk.speaker}")
            
            # Show topic analysis
            if chunk.topic_analysis:
                analysis = chunk.topic_analysis[0]
                print(f"  🎯 TOPIC ANALYSIS:")
                print(f"    Category: {analysis.get('primary_category', 'N/A')}")
                print(f"    Topics: {', '.join(analysis.get('specific_topics', ['N/A']))}")
                print(f"    Relevance: {analysis.get('relevance_score', 0.0):.2f}")
            
            # Show actual text content
            print(f"  📝 CONTENT:")
            text_lines = chunk.text.split('\n')
            for j, line in enumerate(text_lines[:10]):  # First 10 lines
                if line.strip():
                    print(f"    {line.strip()}")
            
            if len(text_lines) > 10:
                print(f"    ... ({len(text_lines) - 10} more lines)")
            
            print(f"  📏 Length: {len(chunk.text)} characters")
            print("-" * 50)
        
        if len(chunks) > 5:
            print(f"\n... and {len(chunks) - 5} more chunks")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_transcript_processing()
    exit(0 if success else 1)