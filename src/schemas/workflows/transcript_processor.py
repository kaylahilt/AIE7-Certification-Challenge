"""
SRPT Transcript Processing Pipeline

Main orchestrator for transcript processing using modular components.
Clean, focused implementation using LLM-based classification.
"""

# Core components - simplified architecture  
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

from .document_processor import DocumentProcessor
from ..core.transcript.transcript_models import TranscriptMetadata, TranscriptChunk
from ..core.transcript.pdf_processor import PDFProcessor
from ..core.transcript.llm_classifier import TopicAnalyzer
from ..core.transcript.chunking_strategies import IntelligentTranscriptChunker


class TranscriptProcessor(DocumentProcessor):
    """
    Simplified biotech transcript processor focused on topic analysis
    
    Uses modular components for:
    - PDF extraction and cleaning
    - LLM-based topic analysis only
    - Investment-focused chunking strategies
    """
    
    def __init__(self):
        super().__init__()
        
        # Initialize intelligent components
        self.pdf_processor = PDFProcessor()
        self.topic_analyzer = TopicAnalyzer()
        self.chunker = IntelligentTranscriptChunker(topic_analyzer=self.topic_analyzer)
        
    def process_srpt_pdf_transcript(self, pdf_path: str) -> Dict[str, Any]:
        """
        Main processing function for biotech PDF transcripts
        
        Returns:
        {
            'metadata': TranscriptMetadata,
            'chunks': List[TranscriptChunk],
            'raw_sections': Dict[str, str]  # For debugging
        }
        """
        print(f"🔬 Processing biotech transcript: {Path(pdf_path).name}")
        
        # Step 1: Extract metadata from filename using simple parsing
        metadata = self._extract_simple_metadata(pdf_path)
        
        # Step 2: Extract and clean text from PDF
        raw_text, total_pages = self.pdf_processor.extract_pdf_text(pdf_path)
        
        # Step 3: Parse transcript into sections using heuristics
        sections = self.pdf_processor.parse_transcript_sections(raw_text)
        
        # Step 4: Create document metadata (no participant extraction)
        doc_metadata = TranscriptMetadata(
            document_id=metadata['document_id'],
            company="SRPT",  # Could be made dynamic for multi-company support
            date=metadata['date'],
            quarter=metadata['quarter'],
            call_type=metadata['call_type'],
            participants={'executives': [], 'analysts': []},  # Simple empty lists
            total_pages=total_pages,
            total_chunks=0  # Will update after chunking
        )
        
        # Step 5: Generate investment-focused chunks with LLM topic analysis
        chunks = self.chunker.generate_investment_chunks(sections, doc_metadata)
        
        # Step 6: Update metadata
        doc_metadata.total_chunks = len(chunks)
        
        print(f"✅ Successfully processed: {len(chunks)} chunks from {total_pages} pages")
        
        return {
            'metadata': doc_metadata,
            'chunks': chunks,
            'raw_sections': sections
        }
    
    def _extract_simple_metadata(self, pdf_path: str) -> Dict[str, Any]:
        """
        Simple metadata extraction using filename parsing only
        """
        filename = Path(pdf_path).stem
        
        # Extract date
        date_part = filename[:8]
        try:
            date = datetime.strptime(date_part, '%Y%m%d')
        except:
            date = datetime.now()
            
        # Simple call type detection
        if 'ET-E' in filename:
            call_type = 'earnings'
        elif 'ET-SS' in filename:
            call_type = 'special'
        elif 'ET-CP' in filename:
            call_type = 'conference'
        elif 'ET-AS' in filename:
            call_type = 'analyst'
        else:
            call_type = 'earnings'
        
        # For earnings calls, infer quarter from filename with correct timing
        if call_type == 'earnings' and 'Q' in filename:
            if 'Q1' in filename:
                quarter = f"Q1_{date.year}" if date.month >= 5 else f"Q1_{date.year - 1}"
            elif 'Q2' in filename:
                quarter = f"Q2_{date.year}"
            elif 'Q3' in filename:
                quarter = f"Q3_{date.year}"
            elif 'Q4' in filename:
                quarter = f"Q4_{date.year - 1}"  # Q4 reported in following year
            else:
                quarter = f"Q{(date.month - 1) // 3 + 1}_{date.year}"
        else:
            quarter = f"Q{(date.month - 1) // 3 + 1}_{date.year}"
            
        document_id = f"SRPT_{quarter}_{call_type}_{date.strftime('%Y%m%d')}"
        
        return {
            'document_id': document_id,
            'date': date,
            'quarter': quarter,
            'call_type': call_type
        }
    
    def process_all_transcripts(self, transcripts_dir: str = "data/raw") -> List[Dict[str, Any]]:
        """
        Process all transcript PDFs in directory
        
        Args:
            transcripts_dir: Directory containing PDF transcripts
            
        Returns:
            List of processed transcript results
        """
        transcripts_path = Path(transcripts_dir)
        pdf_files = list(transcripts_path.glob("*.pdf"))
        
        print(f"🔍 Found {len(pdf_files)} PDF transcripts to process")
        
        processed_transcripts = []
        
        for pdf_file in sorted(pdf_files):
            try:
                result = self.process_srpt_pdf_transcript(str(pdf_file))
                processed_transcripts.append(result)
                
            except Exception as e:
                print(f"❌ Error processing {pdf_file.name}: {str(e)}")
                
        print(f"🎉 Successfully processed {len(processed_transcripts)} transcripts")
        return processed_transcripts
    

# Example usage and testing
if __name__ == "__main__":
    print("🧬 Testing Modular Transcript Processor")
    print("=" * 50)
    
    processor = TranscriptProcessor()
    
    # Test with single transcript
    sample_transcript = "data/raw/20250506 - ET-E - SRPT - Sarepta Therapeutics Inc Q1 - 4 pages.pdf"
    
    if Path(sample_transcript).exists():
        result = processor.process_srpt_pdf_transcript(sample_transcript)
        
        print(f"\n=== PROCESSING RESULTS ===")
        print(f"Document ID: {result['metadata'].document_id}")
        print(f"Date: {result['metadata'].date}")
        print(f"Call Type: {result['metadata'].call_type}")
        print(f"Quarter: {result['metadata'].quarter}")
        print(f"Total Chunks: {result['metadata'].total_chunks}")
        print(f"Executives: {result['metadata'].participants['executives']}")
        print(f"Analysts: {len(result['metadata'].participants['analysts'])} analysts")
        
        # Show sample chunks with dynamic topic analysis
        print(f"\n=== SAMPLE CHUNKS WITH DYNAMIC TOPICS ===")
        for i, chunk in enumerate(result['chunks'][:3]):
            print(f"\nChunk {i+1} ({chunk.section_type}):")
            print(f"Speaker: {chunk.speaker}")
            if chunk.topic_analysis:
                for topic in chunk.topic_analysis:
                    print(f"Category: {topic.get('primary_category', 'N/A')}")
                    print(f"Topics: {', '.join(topic.get('specific_topics', []))}")
                    print(f"Relevance: {topic.get('relevance_score', 0.0):.2f}")
            print(f"Text (first 200 chars): {chunk.text[:200]}...")
    else:
        print(f"Sample transcript not found: {sample_transcript}")
        print("Run from project root directory with OPENAI_API_KEY set")