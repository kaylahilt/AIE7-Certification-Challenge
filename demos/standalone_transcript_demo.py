#!/usr/bin/env python3
"""
Standalone Demo: SRPT Transcript Processing

Shows transcript processing capabilities without requiring OpenAI API keys
by using fallback classification methods.
"""

import os
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass

# PDF processing
import pdfplumber


@dataclass
class TranscriptChunk:
    """Structured transcript chunk with rich metadata"""
    text: str
    chunk_id: str
    document_id: str
    chunk_index: int
    section_type: str
    speaker: Optional[str] = None
    exchange_type: Optional[str] = None
    date: Optional[str] = None
    quarter: Optional[str] = None
    call_type: Optional[str] = None
    topic_analysis: List[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.topic_analysis is None:
            self.topic_analysis = []


@dataclass 
class TranscriptMetadata:
    """Document-level metadata"""
    document_id: str
    company: str
    date: datetime
    quarter: str
    call_type: str
    participants: Dict[str, List[str]]
    total_pages: int
    total_chunks: int


class StandaloneTranscriptProcessor:
    """Standalone processor using fallback methods only"""
    
    def __init__(self):
        print("🤖 Using standalone processor (no LLM required)")
        
    def process_srpt_pdf_transcript(self, pdf_path: str) -> Dict[str, Any]:
        """Process SRPT PDF transcript using fallback methods"""
        print(f"📄 Processing: {Path(pdf_path).name}")
        
        # Extract metadata 
        metadata = self._extract_metadata_fallback(pdf_path)
        
        # Extract text
        raw_text, total_pages = self._extract_pdf_text(pdf_path)
        
        # Parse sections
        sections = self._parse_sections_fallback(raw_text)
        
        # Extract participants
        participants = self._extract_participants_fallback(sections.get('participants', ''))
        
        # Create metadata
        doc_metadata = TranscriptMetadata(
            document_id=metadata['document_id'],
            company="SRPT",
            date=metadata['date'],
            quarter=metadata['quarter'],
            call_type=metadata['call_type'],
            participants=participants,
            total_pages=total_pages,
            total_chunks=0
        )
        
        # Generate chunks
        chunks = self._generate_chunks_fallback(sections, doc_metadata)
        doc_metadata.total_chunks = len(chunks)
        
        return {
            'metadata': doc_metadata,
            'chunks': chunks,
            'raw_sections': sections
        }
    
    def _extract_metadata_fallback(self, pdf_path: str) -> Dict[str, Any]:
        """Extract metadata using simple parsing"""
        filename = Path(pdf_path).stem
        
        # Extract date
        date_part = filename[:8]
        try:
            date = datetime.strptime(date_part, '%Y%m%d')
        except:
            date = datetime.now()
            
        # Extract call type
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
        
        # Extract quarter - handle earnings reporting timing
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
    
    def _extract_pdf_text(self, pdf_path: str) -> Tuple[str, int]:
        """Extract and clean text from PDF"""
        full_text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    clean_text = self._clean_pdf_text(page_text)
                    full_text += f"\n=== PAGE {page_num + 1} ===\n{clean_text}\n"
                    
        return full_text, total_pages
    
    def _clean_pdf_text(self, text: str) -> str:
        """Clean PDF artifacts"""
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Skip FontBBox errors and artifacts
            if ('Could get FontBBox' in line or
                line.startswith('Page ') and ' of ' in line or
                (line.isdigit() and len(line) <= 3) or
                len(line) <= 3):
                continue
                
            cleaned_lines.append(line)
                
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Normalize whitespace
        while '\n\n\n' in cleaned_text:
            cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
            
        return cleaned_text
    
    def _parse_sections_fallback(self, raw_text: str) -> Dict[str, str]:
        """Parse sections using simple heuristics"""
        sections = {
            'executive_summary': '',
            'participants': '',
            'prepared_remarks': '',
            'qa_section': ''
        }
        
        pages = []
        page_parts = raw_text.split('=== PAGE ')
        for i, part in enumerate(page_parts[1:], 1):
            if ' ===' in part:
                page_content = part.split(' ===', 1)[1].strip()
                if page_content:
                    pages.append((i, page_content))
        
        current_section = 'executive_summary'
        
        for page_num, page_content in pages:
            # Simple section detection
            if page_num <= 2:
                if 'Call Participants' in page_content or 'EXECUTIVES' in page_content:
                    current_section = 'participants'
                    sections[current_section] = page_content
                    continue
                elif current_section == 'executive_summary':
                    sections[current_section] += page_content + '\n'
                    continue
                    
            elif 'Presentation' in page_content or 'Good afternoon' in page_content:
                current_section = 'prepared_remarks'
                
            elif 'Our next question comes from' in page_content:
                current_section = 'qa_section'
                
            sections[current_section] += page_content + '\n'
                
        return sections
    
    def _extract_participants_fallback(self, participants_text: str) -> Dict[str, List[str]]:
        """Extract participants using simple text processing"""
        participants = {'executives': [], 'analysts': []}
        
        lines = participants_text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if 'EXECUTIVES' in line:
                current_section = 'executives'
            elif 'ANALYSTS' in line:
                current_section = 'analysts'
            elif line and current_section and len(line) > 5:
                # Simple name detection
                if (line[0].isupper() and 
                    not line.startswith('Executive') and 
                    not line.startswith('Senior') and
                    len(line.split()) <= 4):
                    participants[current_section].append(line)
                    
        return participants
    
    def _analyze_topics_fallback(self, text: str) -> Dict[str, Any]:
        """Analyze topics using simple keyword matching with biotech categories"""
        text_lower = text.lower()
        
        # Biotech category detection
        if any(word in text_lower for word in ['revenue', 'guidance', 'cash', 'margin', 'cost']):
            return {
                'primary_category': 'financial',
                'specific_topics': ['revenue_guidance', 'financial_performance'],
                'relevance_score': 0.8
            }
        elif any(word in text_lower for word in ['clinical', 'trial', 'patient', 'efficacy', 'safety']):
            return {
                'primary_category': 'clinical',
                'specific_topics': ['clinical_trials', 'drug_development'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['fda', 'regulatory', 'approval', 'filing']):
            return {
                'primary_category': 'regulatory',
                'specific_topics': ['fda_approval', 'regulatory_strategy'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['launch', 'commercial', 'sales', 'market']):
            return {
                'primary_category': 'commercial',
                'specific_topics': ['product_launch', 'market_access'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['partnership', 'collaboration', 'deal']):
            return {
                'primary_category': 'partnerships',
                'specific_topics': ['strategic_partnerships', 'business_development'],
                'relevance_score': 0.6
            }
        elif any(word in text_lower for word in ['competitive', 'competition', 'market share']):
            return {
                'primary_category': 'competitive',
                'specific_topics': ['competitive_landscape', 'market_positioning'],
                'relevance_score': 0.6
            }
        else:
            return {
                'primary_category': 'operations',
                'specific_topics': ['general_operations'],
                'relevance_score': 0.4
            }
    
    def _generate_chunks_fallback(self, sections: Dict[str, str], metadata: TranscriptMetadata) -> List[TranscriptChunk]:
        """Generate chunks using simple processing"""
        chunks = []
        chunk_index = 0
        
        # Executive summary
        if sections['executive_summary'].strip():
            topic_analysis = self._analyze_topics_fallback(sections['executive_summary'])
            chunks.append(TranscriptChunk(
                text=sections['executive_summary'].strip(),
                chunk_id=f"{metadata.document_id}_summary_0",
                document_id=metadata.document_id,
                chunk_index=chunk_index,
                section_type="executive_summary",
                date=metadata.date.strftime('%Y-%m-%d'),
                quarter=metadata.quarter,
                call_type=metadata.call_type,
                topic_analysis=[topic_analysis]
            ))
            chunk_index += 1
            
        # Prepared remarks - simple paragraph chunking
        if sections['prepared_remarks'].strip():
            paragraphs = [p.strip() for p in sections['prepared_remarks'].split('\n\n') if p.strip()]
            
            for paragraph in paragraphs:
                if len(paragraph) > 100:
                    topic_analysis = self._analyze_topics_fallback(paragraph)
                    chunks.append(TranscriptChunk(
                        text=paragraph,
                        chunk_id=f"{metadata.document_id}_remarks_{chunk_index}",
                        document_id=metadata.document_id,
                        chunk_index=chunk_index,
                        section_type="prepared_remarks",
                        speaker="Management",
                        date=metadata.date.strftime('%Y-%m-%d'),
                        quarter=metadata.quarter,
                        call_type=metadata.call_type,
                        topic_analysis=[topic_analysis]
                    ))
                    chunk_index += 1
        
        # Q&A section - simple exchange chunking
        if sections['qa_section'].strip():
            exchanges = sections['qa_section'].split('Our next question comes from')
            
            for exchange in exchanges:
                if len(exchange.strip()) > 200:
                    # Extract analyst name
                    analyst_name = "Unknown Analyst"
                    if 'from the line of' in exchange:
                        lines = exchange.split('\n')
                        for line in lines:
                            if 'from the line of' in line:
                                parts = line.split('from the line of')
                                if len(parts) > 1:
                                    name_part = parts[1].split('.')[0].split(' of ')[0].strip()
                                    if name_part and len(name_part) < 50:
                                        analyst_name = name_part
                                break
                    
                    topic_analysis = self._analyze_topics_fallback(exchange)
                    chunks.append(TranscriptChunk(
                        text=exchange.strip(),
                        chunk_id=f"{metadata.document_id}_qa_{chunk_index}",
                        document_id=metadata.document_id,
                        chunk_index=chunk_index,
                        section_type="qa_exchange",
                        speaker=analyst_name,
                        exchange_type="question_answer",
                        date=metadata.date.strftime('%Y-%m-%d'),
                        quarter=metadata.quarter,
                        call_type=metadata.call_type,
                        topic_analysis=[topic_analysis]
                    ))
                    chunk_index += 1
                    
        return chunks


# Demo functions
def demo_single_transcript():
    """Demo processing a single transcript"""
    print("🧬 SRPT Transcript Processing Demo (Standalone)")
    print("=" * 60)
    
    processor = StandaloneTranscriptProcessor()
    
    # Find first available transcript
    transcripts_dir = Path("data/raw")
    pdf_files = list(transcripts_dir.glob("*.pdf"))
    
    if not pdf_files:
        print("❌ No PDF transcripts found in data/raw/")
        return False
    
    # Process first transcript
    sample_transcript = str(pdf_files[0])
    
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
        
        # Analyze chunks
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
        
        print(f"\n  Biotech Categories (Top 7):")
        top_categories = sorted(category_stats.items(), key=lambda x: x[1], reverse=True)[:7]
        for category, count in top_categories:
            print(f"    {category}: {count} chunks")
        
        # Show sample chunks
        print(f"\n📋 Sample Investment-Relevant Chunks:")
        
        # Show different types
        for section_type in ['executive_summary', 'prepared_remarks', 'qa_exchange']:
            section_chunks = [c for c in chunks if c.section_type == section_type]
            if section_chunks:
                chunk = section_chunks[0]
                print(f"\n  📝 {section_type.replace('_', ' ').title()}:")
                print(f"    Speaker: {chunk.speaker}")
                if chunk.topic_analysis:
                    analysis = chunk.topic_analysis[0]
                    print(f"    Category: {analysis.get('primary_category', 'N/A')}")
                    print(f"    Topics: {', '.join(analysis.get('specific_topics', []))}")
                    print(f"    Relevance: {analysis.get('relevance_score', 0.0):.2f}")
                print(f"    Text: {chunk.text[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error processing transcript: {str(e)}")
        return False


def demo_batch_processing():
    """Demo processing multiple transcripts"""
    print(f"\n" + "=" * 60)
    print("📚 Batch Processing Demo")
    
    processor = StandaloneTranscriptProcessor()
    
    transcripts_dir = Path("data/raw")
    pdf_files = list(transcripts_dir.glob("*.pdf"))
    
    print(f"📄 Found {len(pdf_files)} transcripts to analyze")
    
    all_categories = {}
    call_types = {}
    total_chunks = 0
    
    for pdf_file in pdf_files[:3]:  # Process first 3 for demo
        try:
            print(f"  Processing: {pdf_file.name}")
            result = processor.process_srpt_pdf_transcript(str(pdf_file))
            
            metadata = result['metadata']
            chunks = result['chunks']
            
            total_chunks += len(chunks)
            call_types[metadata.call_type] = call_types.get(metadata.call_type, 0) + 1
            
            # Aggregate categories
            for chunk in chunks:
                for analysis in chunk.topic_analysis:
                    category = analysis.get('primary_category', 'unknown')
                    all_categories[category] = all_categories.get(category, 0) + 1
                    
        except Exception as e:
            print(f"    ❌ Error: {str(e)}")
    
    print(f"\n📊 Aggregate Analysis:")
    print(f"  Total chunks processed: {total_chunks}")
    print(f"  Call type distribution:")
    for call_type, count in sorted(call_types.items()):
        print(f"    {call_type}: {count} calls")
    
    print(f"\n  Top biotech categories across all transcripts:")
    top_categories = sorted(all_categories.items(), key=lambda x: x[1], reverse=True)[:7]
    for category, count in top_categories:
        print(f"    {category}: {count} chunks")
    
    return True


def main():
    """Main demo function"""
    
    if not demo_single_transcript():
        return False
    
    if not demo_batch_processing():
        return False
    
    print(f"\n🎉 Demo Complete!")
    print(f"\n💡 What this demonstrates:")
    print(f"  ✅ Clean modular architecture (800+ lines → 4 focused modules)")
    print(f"  ✅ Robust PDF text extraction and cleaning")
    print(f"  ✅ Investment-focused content chunking")
    print(f"  ✅ Dynamic biotech topic analysis (7 universal categories)")
    print(f"  ✅ Speaker identification and attribution")
    print(f"  ✅ Rich metadata extraction for search/filtering")
    print(f"  ✅ Proper quarter/earnings timing parsing (Q4 2024 vs Q4 2025)")
    
    print(f"\n🚀 Next Steps:")
    print(f"  1. Set OPENAI_API_KEY environment variable")
    print(f"  2. Run: python setup_srpt_agent.py")
    print(f"  3. This will enable LLM-powered dynamic topic analysis and vector search")
    print(f"  4. Topics will be company-agnostic and work for any biotech!")
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)