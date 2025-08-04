"""
PDF Processing for Transcript Analysis

Handles PDF text extraction, cleaning, and section parsing.
"""

from typing import Tuple, Dict
from pathlib import Path

import pdfplumber


class PDFProcessor:
    """
    Handles PDF text extraction and cleaning for transcript processing
    """
    
    def __init__(self):
        pass
    
    def extract_pdf_text(self, pdf_path: str) -> Tuple[str, int]:
        """
        Extract clean text from PDF, removing artifacts
        
        Returns:
            Tuple of (cleaned_text, total_pages)
        """
        full_text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    # Clean PDF artifacts
                    clean_text = self._clean_pdf_artifacts(page_text)
                    full_text += f"\n=== PAGE {page_num + 1} ===\n{clean_text}\n"
                    
        return full_text, total_pages
    
    def _clean_pdf_artifacts(self, text: str) -> str:
        """
        Remove PDF parsing artifacts while preserving paragraph structure
        """
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            original_line = line
            line = line.strip()
            
            # Preserve empty lines for paragraph breaks - but mark them
            if not line:
                cleaned_lines.append('')  # Keep empty line for paragraph structure
                continue
                
            # Skip FontBBox errors (these are consistent patterns)
            if 'Could get FontBBox' in line and 'floats' in line:
                continue
                
            # Skip obvious page numbers and headers
            if line.startswith('Page ') and ' of ' in line:
                continue
                
            # Skip standalone numbers (likely page numbers)
            if line.isdigit() and len(line) <= 3:
                continue
                
            # Skip very short lines that are likely artifacts (but not bullet points)
            if len(line) <= 3 and not line.startswith('•'):
                continue
                
            # Keep meaningful content
            cleaned_lines.append(line)
                
        # Join preserving paragraph structure
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Normalize excessive line breaks (3+ becomes 2)
        while '\n\n\n' in cleaned_text:
            cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
            
        return cleaned_text
    
    def parse_transcript_sections(self, raw_text: str) -> Dict[str, str]:
        """
        Parse transcript into major sections using content-based splitting
        """
        sections = {
            'executive_summary': '',
            'participants': '',
            'prepared_remarks': '',
            'qa_section': ''
        }
        
        # Remove page markers for content-based parsing
        clean_text = raw_text
        while '=== PAGE ' in clean_text:
            start = clean_text.find('=== PAGE ')
            end = clean_text.find(' ===', start)
            if end != -1:
                clean_text = clean_text[:start] + clean_text[end + 4:]
            else:
                break
        
        # Find Q&A section first (most distinctive markers)
        qa_markers = [
            'Question and Answer',           # The one you found!
            'Thank you for the question',
            'Q&A Session', 
            'Question-and-Answer Session',
            'Our next question comes from',
            'Questions & Answers'
        ]
        
        qa_start_pos = None
        for marker in qa_markers:
            pos = clean_text.find(marker)
            if pos != -1:
                if qa_start_pos is None or pos < qa_start_pos:
                    qa_start_pos = pos
        
        if qa_start_pos:
            # Split at Q&A boundary
            pre_qa_text = clean_text[:qa_start_pos].strip()
            qa_text = clean_text[qa_start_pos:].strip()
            sections['qa_section'] = qa_text
        else:
            pre_qa_text = clean_text
            sections['qa_section'] = ''
        
        # Process content before Q&A section
        # Find presentation start
        presentation_markers = ['Presentation', 'Good afternoon, and welcome']
        presentation_start_pos = None
        
        for marker in presentation_markers:
            pos = pre_qa_text.find(marker)
            if pos != -1:
                if presentation_start_pos is None or pos < presentation_start_pos:
                    presentation_start_pos = pos
        
        if presentation_start_pos:
            # Content before presentation = executive summary + participants
            header_content = pre_qa_text[:presentation_start_pos].strip()
            prepared_content = pre_qa_text[presentation_start_pos:].strip()
            sections['prepared_remarks'] = prepared_content
            
            # Split header content into executive summary and participants
            if 'Call Participants' in header_content or 'EXECUTIVES' in header_content:
                # Find participants section
                participants_markers = ['Call Participants', 'EXECUTIVES']
                participants_pos = None
                
                for marker in participants_markers:
                    pos = header_content.find(marker)
                    if pos != -1:
                        if participants_pos is None or pos < participants_pos:
                            participants_pos = pos
                
                if participants_pos:
                    sections['executive_summary'] = header_content[:participants_pos].strip()
                    sections['participants'] = header_content[participants_pos:].strip()
                else:
                    sections['executive_summary'] = header_content
            else:
                sections['executive_summary'] = header_content
        else:
            # No clear presentation start found, treat all as prepared remarks
            sections['prepared_remarks'] = pre_qa_text
            
        return sections