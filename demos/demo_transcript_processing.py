#!/usr/bin/env python3
"""
Demo: SRPT Transcript Processing Capabilities

Shows what the transcript processor can extract from SRPT earnings calls
without requiring OpenAI API keys or vector database setup.
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path("src/schemas/workflows")))

# For demo purposes, create a standalone version that doesn't require OpenAI
# Import the main processor but use fallback methods
import sys
sys.path.append("src/schemas/workflows")

# We'll need to create a standalone version for the demo


def demo_single_transcript():
    """Demo processing a single transcript"""
    print("🧬 SRPT Transcript Processing Demo")
    print("=" * 50)
    
    processor = StandaloneTranscriptProcessor()
    
    # Find first available transcript
    transcripts_dir = Path("data/raw")
    pdf_files = list(transcripts_dir.glob("*.pdf"))
    
    if not pdf_files:
        print("❌ No PDF transcripts found in data/raw/")
        print("   Please ensure SRPT transcript PDFs are in the data/raw/ directory")
        return False
    
    # Process first transcript
    sample_transcript = str(pdf_files[0])
    print(f"📄 Processing: {Path(sample_transcript).name}")
    
    try:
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
        
        print(f"\n👥 Participants:")
        print(f"  Executives: {len(metadata.participants['executives'])}")
        for exec_name in metadata.participants['executives'][:5]:
            print(f"    - {exec_name}")
        
        print(f"  Analysts: {len(metadata.participants['analysts'])}")
        for analyst_name in metadata.participants['analysts'][:5]:
            print(f"    - {analyst_name}")
        
        # Analyze chunks by section
        section_stats = {}
        topic_stats = {}
        
        for chunk in chunks:
            # Section type stats
            section = chunk.section_type
            section_stats[section] = section_stats.get(section, 0) + 1
            
            # Topic stats
            for topic in chunk.topic_tags:
                topic_stats[topic] = topic_stats.get(topic, 0) + 1
        
        print(f"\n📊 Content Analysis:")
        print(f"  Section Breakdown:")
        for section, count in sorted(section_stats.items()):
            print(f"    {section}: {count} chunks")
        
        print(f"\n  Investment Topics (Top 8):")
        top_topics = sorted(topic_stats.items(), key=lambda x: x[1], reverse=True)[:8]
        for topic, count in top_topics:
            print(f"    {topic}: {count} chunks")
        
        # Show sample chunks
        print(f"\n📋 Sample Investment-Relevant Chunks:")
        
        # Executive summary
        exec_summary = [c for c in chunks if c.section_type == "executive_summary"]
        if exec_summary:
            chunk = exec_summary[0]
            print(f"\n  🎯 Executive Summary:")
            print(f"    Topics: {', '.join(chunk.topic_tags)}")
            print(f"    Text: {chunk.text[:300]}...")
        
        # Financial content
        financial_chunks = [c for c in chunks if 'financial_guidance' in c.topic_tags]
        if financial_chunks:
            chunk = financial_chunks[0]
            print(f"\n  💰 Financial Content:")
            print(f"    Speaker: {chunk.speaker}")
            print(f"    Section: {chunk.section_type}")
            print(f"    Text: {chunk.text[:300]}...")
        
        # Pipeline content
        pipeline_chunks = [c for c in chunks if 'clinical_pipeline' in c.topic_tags]
        if pipeline_chunks:
            chunk = pipeline_chunks[0]
            print(f"\n  🧪 Pipeline Content:")
            print(f"    Speaker: {chunk.speaker}")
            print(f"    Section: {chunk.section_type}")
            print(f"    Text: {chunk.text[:300]}...")
        
        # Elevidys content
        elevidys_chunks = [c for c in chunks if 'elevidys_launch' in c.topic_tags]
        if elevidys_chunks:
            chunk = elevidys_chunks[0]
            print(f"\n  🚀 Elevidys Launch Content:")
            print(f"    Speaker: {chunk.speaker}")
            print(f"    Section: {chunk.section_type}")
            print(f"    Text: {chunk.text[:300]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error processing transcript: {str(e)}")
        return False


def demo_batch_processing():
    """Demo processing multiple transcripts"""
    print(f"\n" + "=" * 50)
    print("📚 Batch Processing Demo")
    
    processor = StandaloneTranscriptProcessor()
    
    transcripts_dir = Path("data/raw")
    pdf_files = list(transcripts_dir.glob("*.pdf"))
    
    print(f"📄 Found {len(pdf_files)} transcripts to analyze")
    
    all_topics = {}
    call_types = {}
    total_chunks = 0
    
    for pdf_file in pdf_files[:5]:  # Process first 5 for demo
        try:
            print(f"  Processing: {pdf_file.name}")
            result = processor.process_srpt_pdf_transcript(str(pdf_file))
            
            metadata = result['metadata']
            chunks = result['chunks']
            
            total_chunks += len(chunks)
            call_types[metadata.call_type] = call_types.get(metadata.call_type, 0) + 1
            
            # Aggregate topics
            for chunk in chunks:
                for topic in chunk.topic_tags:
                    all_topics[topic] = all_topics.get(topic, 0) + 1
                    
        except Exception as e:
            print(f"    ❌ Error: {str(e)}")
    
    print(f"\n📊 Aggregate Analysis:")
    print(f"  Total chunks processed: {total_chunks}")
    print(f"  Call type distribution:")
    for call_type, count in sorted(call_types.items()):
        print(f"    {call_type}: {count} calls")
    
    print(f"\n  Top investment topics across all transcripts:")
    top_topics = sorted(all_topics.items(), key=lambda x: x[1], reverse=True)[:10]
    for topic, count in top_topics:
        print(f"    {topic}: {count} chunks")
    
    return True


def main():
    """Main demo function"""
    
    # Single transcript demo
    if not demo_single_transcript():
        return False
    
    # Batch processing demo
    if not demo_batch_processing():
        return False
    
    print(f"\n🎉 Demo Complete!")
    print(f"\n💡 What this demonstrates:")
    print(f"  ✅ Advanced PDF text extraction and cleaning")
    print(f"  ✅ Investment-focused content chunking")
    print(f"  ✅ Automatic topic detection (8 investment themes)")
    print(f"  ✅ Speaker identification and attribution")
    print(f"  ✅ Rich metadata extraction for search/filtering")
    
    print(f"\n🚀 Next Steps:")
    print(f"  1. Set OPENAI_API_KEY environment variable")
    print(f"  2. Run: python setup_srpt_agent.py")
    print(f"  3. This will create the vector database and enable semantic search")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)