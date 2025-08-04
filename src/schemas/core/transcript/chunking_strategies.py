"""
Intelligent Chunking Strategies for Transcript Processing

Uses LLM reasoning to intelligently chunk transcript content.
"""

from typing import List, Dict, Any
from .transcript_models import TranscriptChunk, TranscriptMetadata


class IntelligentTranscriptChunker:
    """
    Intelligently chunks transcript content using LLM reasoning
    instead of brittle regex and text matching
    """
    
    def __init__(self, topic_analyzer=None):
        """
        Initialize chunker with LLM-powered topic analyzer
        
        Args:
            topic_analyzer: LLM-based analyzer for content classification and chunking
        """
        self.topic_analyzer = topic_analyzer
    
    def generate_investment_chunks(self, sections: Dict[str, str], metadata: TranscriptMetadata) -> List[TranscriptChunk]:
        """
        Generate chunks optimized for investment research using intelligent LLM reasoning
        
        Args:
            sections: Dictionary of transcript sections
            metadata: Document metadata
            
        Returns:
            List of structured transcript chunks with intelligent topic analysis
        """
        chunks = []
        chunk_index = 0
        
        # Skip executive summary if it's preprocessed content (contains markers like "Edited version")
        exec_summary = sections['executive_summary'].strip()
        if exec_summary and not self._is_preprocessed_summary(exec_summary):
            print("✅ Processing executive summary (appears to be raw content)")
            summary_chunks = self._chunk_executive_summary_optimally(
                exec_summary, metadata, chunk_index
            )
            chunks.extend(summary_chunks)
            chunk_index += len(summary_chunks)
        elif exec_summary:
            print("⚠️  Skipping executive summary (detected preprocessed content)")
            print("   Contains: analytical summary, not raw transcript")
            
        # Process prepared remarks using intelligent speaker-based chunking
        if sections['prepared_remarks'].strip():
            remark_chunks = self._chunk_prepared_remarks_intelligently(
                sections['prepared_remarks'], metadata, chunk_index
            )
            chunks.extend(remark_chunks)
            chunk_index += len(remark_chunks)
            
        # Process Q&A section using intelligent exchange extraction
        if sections['qa_section'].strip():
            qa_chunks = self._chunk_qa_section_intelligently(
                sections['qa_section'], metadata, chunk_index
            )
            chunks.extend(qa_chunks)
            
        return chunks
    
    def _chunk_executive_summary_optimally(self, summary_text: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """
        Break executive summary into optimal 500-1000 character chunks using lines and bullet points
        """
        chunks = []
        chunk_index = start_index
        
        # First try paragraphs, then try bullet points, then fall back to lines
        paragraphs = [p.strip() for p in summary_text.split('\n\n') if p.strip()]
        
        # If it's one massive paragraph, try splitting by bullet points first
        if len(paragraphs) == 1 and len(paragraphs[0]) > 2000:
            print("📝 Executive summary is one massive paragraph, trying bullet point splits...")
            
            # Split by bullet points to create natural paragraphs
            bullet_sections = self._split_by_bullets(summary_text)
            
            if len(bullet_sections) > 1:
                print(f"✅ Split into {len(bullet_sections)} bullet sections")
                chunks_to_process = bullet_sections
            else:
                print("📝 No bullet points found, splitting by lines...")
                lines = [line.strip() for line in summary_text.split('\n') if line.strip()]
                chunks_to_process = self._group_lines_into_chunks(lines)
        else:
            chunks_to_process = paragraphs
        
        current_chunk = ""
        
        for text_block in chunks_to_process:
            # Skip very short text blocks  
            if len(text_block) < 50:
                continue
                
            # If adding this block would exceed 1000 chars, save current chunk
            if len(current_chunk) + len(text_block) > 1000 and current_chunk:
                if len(current_chunk) > 200:  # Only save if substantial
                    topic_analysis = self._analyze_topic_intelligently(current_chunk)
                    
                    chunks.append(TranscriptChunk(
                        text=current_chunk.strip(),
                        chunk_id=f"{metadata.document_id}_summary_{len(chunks)}",
                        document_id=metadata.document_id,
                        chunk_index=chunk_index,
                        section_type="executive_summary",
                        speaker="Executive Summary",
                        date=metadata.date.strftime('%Y-%m-%d'),
                        quarter=metadata.quarter,
                        call_type=metadata.call_type,
                        topic_analysis=[topic_analysis]
                    ))
                    chunk_index += 1
                
                current_chunk = text_block
            else:
                # Add text block with spacing
                if current_chunk:
                    current_chunk += "\n" + text_block
                else:
                    current_chunk = text_block
        
        # Save final chunk if substantial
        if current_chunk and len(current_chunk) > 200:
            topic_analysis = self._analyze_topic_intelligently(current_chunk)
            
            chunks.append(TranscriptChunk(
                text=current_chunk.strip(),
                chunk_id=f"{metadata.document_id}_summary_{len(chunks)}",
                document_id=metadata.document_id,
                chunk_index=chunk_index,
                section_type="executive_summary",
                speaker="Executive Summary",
                date=metadata.date.strftime('%Y-%m-%d'),
                quarter=metadata.quarter,
                call_type=metadata.call_type,
                topic_analysis=[topic_analysis]
            ))
        
        return chunks
    
    def _pre_chunk_large_section(self, text: str, max_size: int = 4000) -> List[str]:
        """
        Pre-chunk large sections into manageable pieces for LLM processing
        """
        if len(text) <= max_size:
            return [text]
        
        chunks = []
        
        # First try splitting by double newlines (paragraphs)
        paragraphs = text.split('\n\n')
        
        current_chunk = ""
        for paragraph in paragraphs:
            # If adding this paragraph would exceed max_size, save current chunk
            if current_chunk and len(current_chunk) + len(paragraph) > max_size:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = paragraph
            else:
                if current_chunk:
                    current_chunk += '\n\n' + paragraph
                else:
                    current_chunk = paragraph
                    
            # If single paragraph is too large, split it further
            if len(current_chunk) > max_size * 1.5:  # 1.5x to allow some flexibility
                # Split by sentences
                sentences = current_chunk.split('. ')
                if len(sentences) > 1:
                    partial_chunk = ""
                    for sentence in sentences[:-1]:  # All but last
                        sentence_with_period = sentence + '. '
                        if partial_chunk and len(partial_chunk) + len(sentence_with_period) > max_size:
                            if partial_chunk.strip():
                                chunks.append(partial_chunk.strip())
                            partial_chunk = sentence_with_period
                        else:
                            partial_chunk += sentence_with_period
                    
                    # Handle the last sentence (might not have period)
                    last_sentence = sentences[-1]
                    if partial_chunk and len(partial_chunk) + len(last_sentence) > max_size:
                        if partial_chunk.strip():
                            chunks.append(partial_chunk.strip())
                        current_chunk = last_sentence
                    else:
                        current_chunk = partial_chunk + last_sentence
                        
        # Add final chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
            
        return chunks
    
    def _is_preprocessed_summary(self, text: str) -> bool:
        """
        Detect if executive summary contains preprocessed analytical content rather than raw transcript
        """
        preprocessed_markers = [
            "(Edited version)",
            "Summary NEW", 
            "Positives Negatives Outlook",
            "From Earnings Call",
            "Key Highlights",
            "Investment Thesis",
            "Bull Case",
            "Bear Case"
        ]
        
        text_sample = text[:1000].lower()  # Check first 1000 chars
        
        # If multiple markers found, it's definitely preprocessed
        marker_count = sum(1 for marker in preprocessed_markers if marker.lower() in text_sample)
        
        return marker_count >= 2  # 2+ markers = preprocessed content
    
    def _split_by_bullets(self, text: str) -> List[str]:
        """
        Split text by bullet points (•) to create natural paragraphs
        """
        # Split by bullet points
        parts = text.split('•')
        sections = []
        
        # Process each part
        for i, part in enumerate(parts):
            part = part.strip()
            if not part:
                continue
                
            # Add bullet back (except for first part which is usually header)
            if i > 0 and len(part) > 50:  # Only substantial content
                part = '• ' + part
                
            # Further split very long bullet sections  
            if len(part) > 1500:
                # Split long bullet sections by sentences
                sentences = [s.strip() + '.' for s in part.split('.') if s.strip()]
                current_section = ""
                
                for sentence in sentences:
                    if len(current_section) + len(sentence) > 800 and current_section:
                        sections.append(current_section.strip())
                        current_section = sentence
                    else:
                        if current_section:
                            current_section += " " + sentence
                        else:
                            current_section = sentence
                
                if current_section:
                    sections.append(current_section.strip())
            else:
                sections.append(part)
        
        # Filter out very short sections
        return [s for s in sections if len(s) > 100]
    
    def _group_lines_into_chunks(self, lines: List[str]) -> List[str]:
        """
        Group lines into logical chunks for processing
        """
        chunks = []
        current_group = []
        current_size = 0
        
        for line in lines:
            # Start new group if we hit size limit
            if current_size + len(line) > 800 and current_group:
                chunks.append('\n'.join(current_group))
                current_group = [line]
                current_size = len(line)
            else:
                current_group.append(line)
                current_size += len(line) + 1  # +1 for newline
        
        # Add final group
        if current_group:
            chunks.append('\n'.join(current_group))
        
        return chunks
    
    def _chunk_prepared_remarks_intelligently(self, remarks_text: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """
        Intelligently chunk prepared remarks using LLM reasoning to identify speakers and natural breaks
        """
        chunks = []
        chunk_index = start_index
        
        if not self.topic_analyzer:
            # Fallback to simple chunking if no LLM available
            return self._fallback_chunk_remarks(remarks_text, metadata, start_index)
        
        # If section is too large (>5000 chars), pre-chunk it first
        if len(remarks_text) > 5000:
            print(f"📝 Large prepared remarks section ({len(remarks_text):,} chars), pre-chunking...")
            pre_chunks = self._pre_chunk_large_section(remarks_text, max_size=4000)
            print(f"✅ Split into {len(pre_chunks)} manageable pieces")
        else:
            pre_chunks = [remarks_text]
        
        try:
            for i, text_piece in enumerate(pre_chunks):
                print(f"🔄 Processing piece {i+1}/{len(pre_chunks)} ({len(text_piece)} chars)")
                
                # Use LLM to intelligently identify speaker content and chunk it
                speaker_analysis = self.topic_analyzer.chunk_speaker_content_intelligently(text_piece)
                
                speaker_name = speaker_analysis.get('speaker_name', 'Management')
                speaker_role = speaker_analysis.get('speaker_role', 'executive')
                content_chunks = speaker_analysis.get('content_chunks', [])
                
                # Consolidate chunks to ensure proper sizing (300-800 chars)
                properly_sized_chunks = self._ensure_proper_chunk_sizes(content_chunks)
                
                for chunk_text in properly_sized_chunks:
                    topic_analysis = self._analyze_topic_intelligently(chunk_text)
                    
                    chunks.append(TranscriptChunk(
                        text=chunk_text.strip(),
                        chunk_id=f"{metadata.document_id}_remarks_{chunk_index}",
                        document_id=metadata.document_id,
                        chunk_index=chunk_index,
                        section_type="prepared_remarks",
                        speaker=speaker_name,
                        date=metadata.date.strftime('%Y-%m-%d'),
                        quarter=metadata.quarter,
                        call_type=metadata.call_type,
                        topic_analysis=[topic_analysis]
                    ))
                    chunk_index += 1
                    
        except Exception as e:
            print(f"⚠️  Intelligent remarks chunking failed: {str(e)}")
            return self._fallback_chunk_remarks(remarks_text, metadata, start_index)
                    
        return chunks
    
    def _create_speaker_chunks(self, content_lines: List[str], speaker: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """Create chunks from speaker content"""
        chunks = []
        chunk_index = start_index
        
        full_content = '\n'.join(content_lines)
        paragraphs = [p.strip() for p in full_content.split('\n\n') if p.strip()]
        
        for paragraph in paragraphs:
            if len(paragraph) > 100:  # Only meaningful paragraphs
                topic_analysis = self._analyze_topic(paragraph)
                
                chunks.append(TranscriptChunk(
                    text=paragraph,
                    chunk_id=f"{metadata.document_id}_remarks_{chunk_index}",
                    document_id=metadata.document_id,
                    chunk_index=chunk_index,
                    section_type="prepared_remarks",
                    speaker=speaker,
                    date=metadata.date.strftime('%Y-%m-%d'),
                    quarter=metadata.quarter,
                    call_type=metadata.call_type,
                    topic_analysis=[topic_analysis]
                ))
                chunk_index += 1
                
        return chunks
    
    def _chunk_qa_section_intelligently(self, qa_text: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """
        Intelligently extract Q&A exchanges using LLM reasoning
        """
        chunks = []
        chunk_index = start_index
        
        if not self.topic_analyzer:
            # Fallback to simple chunking if no LLM available
            return self._fallback_chunk_qa(qa_text, metadata, start_index)
        
        # If Q&A section is too large (>5000 chars), pre-chunk it first
        if len(qa_text) > 5000:
            print(f"❓ Large Q&A section ({len(qa_text):,} chars), pre-chunking...")
            pre_chunks = self._pre_chunk_large_section(qa_text, max_size=4000)
            print(f"✅ Split into {len(pre_chunks)} manageable pieces")
        else:
            pre_chunks = [qa_text]
        
        try:
            for i, text_piece in enumerate(pre_chunks):
                print(f"🔄 Processing Q&A piece {i+1}/{len(pre_chunks)} ({len(text_piece)} chars)")
                
                # Use LLM to intelligently extract Q&A exchanges
                qa_analysis = self.topic_analyzer.extract_qa_exchanges_intelligently(text_piece)
                exchanges = qa_analysis.get('exchanges', [])
                
                for exchange in exchanges:
                    question = exchange.get('question', '')
                    answer = exchange.get('answer', '')
                    analyst = exchange.get('analyst', 'Unknown Analyst')
                    
                    # Combine question and answer for full context
                    full_exchange = f"Question: {question}\n\nAnswer: {answer}"
                    
                    # Ensure proper chunk sizing (300-800 chars)
                    if 300 <= len(full_exchange.strip()) <= 800:
                        topic_analysis = self._analyze_topic_intelligently(full_exchange)
                        
                        chunks.append(TranscriptChunk(
                            text=full_exchange.strip(),
                            chunk_id=f"{metadata.document_id}_qa_{chunk_index}",
                            document_id=metadata.document_id,
                            chunk_index=chunk_index,
                            section_type="qa_exchange",
                            speaker=analyst,
                            exchange_type="question_answer",
                            date=metadata.date.strftime('%Y-%m-%d'),
                            quarter=metadata.quarter,
                            call_type=metadata.call_type,
                            topic_analysis=[topic_analysis]
                        ))
                        chunk_index += 1
                    
        except Exception as e:
            print(f"⚠️  Intelligent Q&A chunking failed: {str(e)}")
            return self._fallback_chunk_qa(qa_text, metadata, start_index)
            
        return chunks
    
    def _extract_qa_exchanges(self, qa_text: str) -> List[str]:
        """Extract individual Q&A exchanges"""
        exchanges = []
        
        # Split by the common pattern "Our next question comes from"
        parts = qa_text.split('Our next question comes from')
        
        for i, part in enumerate(parts):
            if i == 0 and not part.strip().startswith('Our next question'):
                # First part might not start with the pattern
                if part.strip() and len(part.strip()) > 200:
                    exchanges.append(part.strip())
            else:
                # Reconstruct the exchange with the split pattern
                exchange = 'Our next question comes from' + part
                if len(exchange.strip()) > 200:
                    exchanges.append(exchange.strip())
        
        return exchanges
    
    def _extract_analyst_name(self, exchange_text: str) -> str:
        """Extract analyst name from Q&A exchange"""
        analyst_name = "Unknown Analyst"
        
        if 'from the line of' in exchange_text:
            try:
                # Find the line with analyst name
                lines = exchange_text.split('\n')
                for line in lines:
                    if 'from the line of' in line:
                        # Extract name between "from the line of" and next delimiter
                        parts = line.split('from the line of')
                        if len(parts) > 1:
                            name_part = parts[1].split('.')[0].split(' of ')[0].strip()
                            if name_part and len(name_part) < 50:  # Reasonable name length
                                analyst_name = name_part
                        break
            except:
                analyst_name = "Unknown Analyst"
        
        return analyst_name
    
    def _analyze_topic_intelligently(self, text: str) -> Dict[str, Any]:
        """
        Analyze topic using LLM reasoning with fallback
        """
        if self.topic_analyzer:
            try:
                return self.topic_analyzer.analyze_topic_dynamically(text)
            except Exception as e:
                print(f"⚠️  Topic analysis failed: {str(e)}")
        
        # Fallback: simple keyword-based analysis
        return self._fallback_topic_analysis(text)
    
    def _ensure_proper_chunk_sizes(self, raw_chunks: List[str], min_size: int = 300, max_size: int = 800) -> List[str]:
        """
        Ensure all chunks are within the optimal 300-800 character range
        - Combine small chunks together
        - Split large chunks appropriately
        """
        if not raw_chunks:
            return []
        
        properly_sized_chunks = []
        current_chunk = ""
        
        for chunk in raw_chunks:
            chunk = chunk.strip()
            if not chunk:
                continue
                
            # If chunk is already properly sized, use it
            if min_size <= len(chunk) <= max_size:
                # Save any accumulated chunk first
                if current_chunk and len(current_chunk) >= min_size:
                    properly_sized_chunks.append(current_chunk.strip())
                    current_chunk = ""
                elif current_chunk:
                    # Try to combine with next chunk
                    combined = current_chunk + "\n\n" + chunk
                    if len(combined) <= max_size:
                        properly_sized_chunks.append(combined.strip())
                        current_chunk = ""
                        continue
                    else:
                        # Save current and start new
                        if len(current_chunk) >= min_size:
                            properly_sized_chunks.append(current_chunk.strip())
                        current_chunk = chunk
                        continue
                
                properly_sized_chunks.append(chunk)
                
            # If chunk is too small, accumulate it
            elif len(chunk) < min_size:
                if current_chunk:
                    combined = current_chunk + "\n\n" + chunk
                    if len(combined) <= max_size:
                        current_chunk = combined
                    else:
                        # Save current chunk if it's big enough
                        if len(current_chunk) >= min_size:
                            properly_sized_chunks.append(current_chunk.strip())
                        current_chunk = chunk
                else:
                    current_chunk = chunk
                    
            # If chunk is too large, split it
            else:  # len(chunk) > max_size
                # Save any accumulated chunk first
                if current_chunk and len(current_chunk) >= min_size:
                    properly_sized_chunks.append(current_chunk.strip())
                    current_chunk = ""
                
                # Split large chunk by sentences, then paragraphs
                split_chunks = self._split_large_chunk(chunk, max_size)
                for split_chunk in split_chunks:
                    if len(split_chunk) >= min_size:
                        properly_sized_chunks.append(split_chunk.strip())
                    else:
                        # Accumulate small split
                        if current_chunk:
                            combined = current_chunk + "\n\n" + split_chunk
                            if len(combined) <= max_size:
                                current_chunk = combined
                            else:
                                if len(current_chunk) >= min_size:
                                    properly_sized_chunks.append(current_chunk.strip())
                                current_chunk = split_chunk
                        else:
                            current_chunk = split_chunk
        
        # Handle final accumulated chunk
        if current_chunk:
            if len(current_chunk) >= min_size:
                properly_sized_chunks.append(current_chunk.strip())
            elif properly_sized_chunks:
                # Try to merge with last chunk if possible
                last_chunk = properly_sized_chunks.pop()
                combined = last_chunk + "\n\n" + current_chunk
                if len(combined) <= max_size:
                    properly_sized_chunks.append(combined.strip())
                else:
                    # Keep separate if last chunk was already at good size
                    properly_sized_chunks.append(last_chunk)
                    if len(current_chunk) >= 200:  # More lenient for final chunk
                        properly_sized_chunks.append(current_chunk.strip())
        
        return properly_sized_chunks
    
    def _split_large_chunk(self, chunk: str, max_size: int) -> List[str]:
        """Split a large chunk into smaller pieces"""
        if len(chunk) <= max_size:
            return [chunk]
        
        # Try splitting by double newlines first (paragraphs)
        paragraphs = chunk.split('\n\n')
        if len(paragraphs) > 1:
            result = []
            current_group = ""
            
            for paragraph in paragraphs:
                if current_group and len(current_group) + len(paragraph) > max_size:
                    result.append(current_group.strip())
                    current_group = paragraph
                else:
                    if current_group:
                        current_group += '\n\n' + paragraph
                    else:
                        current_group = paragraph
                        
                # If single paragraph is still too large, split by sentences
                if len(current_group) > max_size * 1.2:  # Allow some flexibility
                    sentences = current_group.split('. ')
                    if len(sentences) > 1:
                        sentence_group = ""
                        for sentence in sentences[:-1]:
                            sentence_with_period = sentence + '. '
                            if sentence_group and len(sentence_group) + len(sentence_with_period) > max_size:
                                result.append(sentence_group.strip())
                                sentence_group = sentence_with_period
                            else:
                                sentence_group += sentence_with_period
                        
                        # Handle last sentence
                        last_sentence = sentences[-1]
                        if sentence_group and len(sentence_group) + len(last_sentence) <= max_size:
                            current_group = sentence_group + last_sentence
                        else:
                            if sentence_group:
                                result.append(sentence_group.strip())
                            current_group = last_sentence
            
            if current_group:
                result.append(current_group.strip())
            
            return result
        else:
            # Single paragraph - split by sentences as last resort
            sentences = chunk.split('. ')
            if len(sentences) > 1:
                result = []
                current_group = ""
                
                for sentence in sentences[:-1]:
                    sentence_with_period = sentence + '. '
                    if current_group and len(current_group) + len(sentence_with_period) > max_size:
                        result.append(current_group.strip())
                        current_group = sentence_with_period
                    else:
                        current_group += sentence_with_period
                
                # Handle last sentence
                last_sentence = sentences[-1]
                if current_group and len(current_group) + len(last_sentence) <= max_size:
                    current_group += last_sentence
                else:
                    if current_group:
                        result.append(current_group.strip())
                    current_group = last_sentence
                
                if current_group:
                    result.append(current_group.strip())
                
                return result
            else:
                # Fallback: just truncate at max_size
                return [chunk[:max_size]]
    
    def _fallback_chunk_remarks(self, remarks_text: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """Simple fallback chunking for prepared remarks"""
        chunks = []
        chunk_index = start_index
        
        # Simple paragraph-based chunking with proper sizing
        paragraphs = [p.strip() for p in remarks_text.split('\n\n') if p.strip() and len(p.strip()) > 50]
        
        # Ensure proper chunk sizes (300-800 chars)
        properly_sized_chunks = self._ensure_proper_chunk_sizes(paragraphs)
        
        for chunk_text in properly_sized_chunks[:50]:  # Increased limit for better coverage
            topic_analysis = self._fallback_topic_analysis(chunk_text)
            
            chunks.append(TranscriptChunk(
                text=chunk_text,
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
            
        return chunks
    
    def _fallback_chunk_qa(self, qa_text: str, metadata: TranscriptMetadata, start_index: int) -> List[TranscriptChunk]:
        """Simple fallback chunking for Q&A section"""
        chunks = []
        chunk_index = start_index
        
        # Simple splitting by common patterns
        parts = qa_text.split('Our next question comes from')
        raw_chunks = []
        
        for i, part in enumerate(parts):
            if len(part.strip()) > 50:
                text = part.strip() if i == 0 else 'Our next question comes from' + part
                raw_chunks.append(text)
        
        # Ensure proper chunk sizes (300-800 chars)
        properly_sized_chunks = self._ensure_proper_chunk_sizes(raw_chunks)
        
        for text in properly_sized_chunks[:20]:  # Limit for better Q&A coverage
            topic_analysis = self._fallback_topic_analysis(text)
            
            chunks.append(TranscriptChunk(
                text=text,
                chunk_id=f"{metadata.document_id}_qa_{chunk_index}",
                document_id=metadata.document_id,
                chunk_index=chunk_index,
                section_type="qa_exchange",
                speaker="Analyst Q&A",
                exchange_type="question_answer",
                date=metadata.date.strftime('%Y-%m-%d'),
                quarter=metadata.quarter,
                call_type=metadata.call_type,
                topic_analysis=[topic_analysis]
            ))
            chunk_index += 1
                    
        return chunks
    
    def _fallback_topic_analysis(self, text: str) -> Dict[str, Any]:
        """Simple fallback topic analysis"""
        text_lower = text.lower()
        
        # Simple category detection based on keywords
        if any(word in text_lower for word in ['revenue', 'guidance', 'cash', 'margin', 'cost']):
            return {
                'primary_category': 'financial',
                'specific_topics': ['financial_performance'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['clinical', 'trial', 'patient', 'efficacy']):
            return {
                'primary_category': 'clinical', 
                'specific_topics': ['clinical_development'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['fda', 'regulatory', 'approval']):
            return {
                'primary_category': 'regulatory',
                'specific_topics': ['regulatory_affairs'],
                'relevance_score': 0.7
            }
        elif any(word in text_lower for word in ['launch', 'commercial', 'sales']):
            return {
                'primary_category': 'commercial',
                'specific_topics': ['commercialization'],
                'relevance_score': 0.7
            }
        else:
            return {
                'primary_category': 'operations',
                'specific_topics': ['general_operations'],
                'relevance_score': 0.4
            }
    
    def _is_substantive_content(self, text: str) -> bool:
        """
        Filter out procedural/administrative content that doesn't add investment value
        """
        if len(text.strip()) < 200:  # Too short to be substantive
            return False
        
        text_lower = text.lower()
        
        # Filter out pure procedural content
        procedural_phrases = [
            'good afternoon and welcome',
            'today\'s program is being recorded',
            'press release is available',
            'joining us on the call today are',
            'after our formal remarks',
            'we\'ll open the call for q&a',
            'forward-looking statements involve risks',
            'please refer to slide',
            'we encourage you to review',
            'the company does not undertake',
            'thank you lisa',
            'thank you all for joining',
            'later this week',
            'slides and supplementary information',
            'on the investors section',
            'filed with the sec'
        ]
        
        # If it's mostly procedural language, filter it out
        procedural_matches = sum(1 for phrase in procedural_phrases if phrase in text_lower)
        if procedural_matches >= 2:  # Multiple procedural phrases
            return False
        
        # Check if it's participant/analyst list (should be skipped but not due to lack of keywords)
        participant_indicators = [
            'research division', 'securities', 'morgan stanley', 'jpmorgan', 'goldman sachs',
            'bank of america', 'jefferies', 'cowen', 'guggenheim', 'william blair',
            'analyst', 'managing director', 'senior analyst'
        ]
        
        participant_matches = sum(1 for indicator in participant_indicators if indicator in text_lower)
        if participant_matches >= 2 and len(text) < 500:  # Likely participant list
            return False
        
        # Keep content that has investment-relevant keywords
        investment_keywords = [
            'revenue', 'guidance', 'cash', 'profit', 'margin', 'earnings', 'growth', 
            'million', 'billion', 'sales', 'commercial', 'clinical', 'trial', 
            'approval', 'fda', 'elevidys', 'development', 'market', 'patient',
            'therapy', 'drug', 'treatment', 'pipeline', 'competitive', 'expenses',
            'sarepta', 'quarter', 'year', 'basis', 'increase', 'decrease'
        ]
        
        investment_matches = sum(1 for keyword in investment_keywords if keyword in text_lower)
        
        # More lenient criteria: Keep if it has investment content OR is substantial discussion
        return investment_matches >= 1 or len(text) > 600