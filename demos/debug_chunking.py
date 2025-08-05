#!/usr/bin/env python3
"""
Debug Chunking Strategy

Let's see why the executive summary isn't being broken into smaller chunks.
"""

import os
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

def debug_chunking():
    """Debug why chunking isn't working properly"""
    
    print("🔍 Debugging Chunking Strategy")
    print("=" * 40)
    
    try:
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        
        processor = TranscriptProcessor()
        
        # Find first transcript
        transcripts_dir = project_root / "data/raw"
        pdf_files = list(transcripts_dir.glob("*.pdf"))
        
        if not pdf_files:
            print("❌ No PDF files found")
            return
            
        sample_transcript = str(pdf_files[0])
        print(f"📄 Analyzing: {Path(sample_transcript).name}")
        
        # Get raw sections first
        raw_text, total_pages = processor.pdf_processor.extract_pdf_text(sample_transcript)
        sections = processor.pdf_processor.parse_transcript_sections(raw_text)
        
        print(f"\n📊 Raw Section Analysis:")
        for section_name, section_content in sections.items():
            print(f"  {section_name}: {len(section_content)} chars")
            
        # Focus on executive summary
        exec_summary = sections.get('executive_summary', '')
        if exec_summary:
            print(f"\n🔍 Executive Summary Analysis:")
            print(f"  Total length: {len(exec_summary)} chars")
            
            # Check paragraph structure
            paragraphs = [p.strip() for p in exec_summary.split('\n\n') if p.strip()]
            print(f"  Paragraphs (\\n\\n split): {len(paragraphs)}")
            
            for i, para in enumerate(paragraphs[:5], 1):
                print(f"    Para {i}: {len(para)} chars - {para[:100]}...")
            
            # Try different splitting methods
            lines = [line.strip() for line in exec_summary.split('\n') if line.strip()]
            print(f"  Lines (\\n split): {len(lines)}")
            
            sentences = [s.strip() for s in exec_summary.split('.') if s.strip()]
            print(f"  Sentences (. split): {len(sentences)}")
            
            # Show first few lines to understand structure
            print(f"\n📝 First 10 lines of executive summary:")
            for i, line in enumerate(lines[:10], 1):
                print(f"    {i:2d}: {line}")
                
            # Test our chunking logic manually
            print(f"\n🧪 Testing Manual Chunking:")
            current_chunk = ""
            chunk_count = 0
            
            for paragraph in paragraphs:
                if len(paragraph) < 50:
                    continue
                    
                if len(current_chunk) + len(paragraph) > 1000 and current_chunk:
                    if len(current_chunk) > 200:
                        chunk_count += 1
                        print(f"  Chunk {chunk_count}: {len(current_chunk)} chars")
                    current_chunk = paragraph
                else:
                    if current_chunk:
                        current_chunk += "\n\n" + paragraph
                    else:
                        current_chunk = paragraph
                        
            if current_chunk and len(current_chunk) > 200:
                chunk_count += 1
                print(f"  Final Chunk {chunk_count}: {len(current_chunk)} chars")
                
            print(f"  Expected total chunks: {chunk_count}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_chunking()