"""
Document Identification and Classification System
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional, Dict, Any
from enum import Enum
import uuid
import json
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

class DocumentType(Enum):
    COMPANY_TRANSCRIPT = "company_transcript"
    PRESS_RELEASE = "press_release" 
    EXPERT_CALL = "expert_call"
    BROKER_RESEARCH = "broker_research"
    REGULATORY_FILING = "regulatory_filing"
    INVESTOR_PRESENTATION = "investor_presentation"
    SCIENTIFIC_PRESENTATION = "scientific_presentation"
    NEWS_ARTICLE = "news_article"
    SCIENTIFIC_LITERATURE = "scientific_literature"

class TranscriptSubType(Enum):
    EARNINGS_CALL = "earnings_call"
    SPECIAL_CALL = "special_call"
    CONFERENCE_PRESENTATION = "conference_presentation"
    R_AND_D_DAY = "r_and_d_day"
    ANALYST_DAY = "analyst_day"
    M_AND_A_CALL = "m_and_a_call"

@dataclass
class DocumentIdentifier:
    """
    Robust document identification system that scales to hundreds of thousands
    """
    # Unique identifier - never changes
    document_uuid: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Human-readable title with structured format
    document_title: str = ""  # "SRPT - Transcript - Earnings - 2024Q1"
    
    # Hierarchical categorization using Enums
    company_ticker: str = ""
    document_year: int = 0
    document_quarter: Optional[int] = None
    document_type: Optional[DocumentType] = None
    document_subtype: str = ""  # Will be enum-based depending on document_type
    
    # Source metadata
    publication_date: Optional[date] = None  # When document was originally published
    source_url: Optional[str] = None
    file_path: str = ""  # Path in data/ folder
    ingestion_date: date = field(default_factory=date.today)
    
    def generate_document_title(self) -> str:
        """
        Generate standardized document title based on type
        
        Examples:
        - "SRPT - Transcript - Earnings - 2024Q1"
        - "SRPT - Press Release - SRP-9003 Phase 3 Topline Data"
        """
        parts = [self.company_ticker]
        
        # Document type mapping
        type_map = {
            DocumentType.COMPANY_TRANSCRIPT: "Transcript",
            DocumentType.PRESS_RELEASE: "Press Release",
            DocumentType.EXPERT_CALL: "Expert Call",
            DocumentType.BROKER_RESEARCH: "Research Report"
        }
        
        if self.document_type:
            parts.append(type_map.get(self.document_type, self.document_type.value.title()))
        else:
            parts.append("Unknown Type")
        
        # Subtype
        if self.document_subtype:
            subtype_clean = self.document_subtype.replace("_", " ").title()
            parts.append(subtype_clean)
        
        # Time period for transcripts
        if self.document_type == DocumentType.COMPANY_TRANSCRIPT and self.document_quarter:
            parts.append(f"{self.document_year}Q{self.document_quarter}")
        elif self.document_year:
            parts.append(str(self.document_year))
            
        return " - ".join(parts)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'document_uuid': self.document_uuid,
            'document_title': self.document_title or self.generate_document_title(),
            'company_ticker': self.company_ticker,
            'document_year': self.document_year,
            'document_quarter': self.document_quarter,
            'document_type': self.document_type.value if self.document_type else None,
            'document_subtype': self.document_subtype,
            'publication_date': self.publication_date.isoformat() if self.publication_date else None,
            'source_url': self.source_url,
            'file_path': self.file_path,
            'ingestion_date': self.ingestion_date.isoformat()
        }

class DocumentClassifier:
    """
    LLM-based document classifier for robust categorization
    """
    
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.1):
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def classify_document(self, document_title: str, document_content: str = "") -> Dict[str, Any]:
        """
        Classify document using LLM with predefined options
        """
        
        # Available options for classification
        transcript_subtypes = [e.value for e in TranscriptSubType]
        
        prompt = f"""
        Classify this document:
        Title: "{document_title}"
        Content snippet: "{document_content[:500]}..."
        
        Choose from:
        Document Types: {[e.value for e in DocumentType]}
        
        If Company Transcript, choose subtype: {transcript_subtypes}
        
        Return JSON with:
        - document_type: selected type
        - document_subtype: selected subtype (if applicable)
        - confidence: 0.0-1.0
        - reasoning: brief explanation
        """
        
        system_message = SystemMessage(content="""
        You are a financial document classifier. Analyze document titles and content 
        to determine the most appropriate document type and subtype.
        
        Always return valid JSON with:
        - document_type: one of the provided options
        - document_subtype: relevant subtype if applicable
        - confidence: float 0.0-1.0
        - reasoning: brief explanation of classification decision
        
        Be precise and use industry knowledge of financial document patterns.
        """)
        
        human_message = HumanMessage(content=prompt)
        
        response = self.llm.invoke([system_message, human_message])
        
        try:
            content = response.content.strip()
            
            # Handle markdown-wrapped JSON
            if content.startswith('```json'):
                content = content[7:]  # Remove ```json
            if content.startswith('```'):
                content = content[3:]   # Remove ```
            if content.endswith('```'):
                content = content[:-3]  # Remove closing ```
            
            content = content.strip()
            return json.loads(content)
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error in document classification: {e}")
            print(f"Raw response: {response.content}")
            # Return a fallback response
            return {
                'document_type': 'company_transcript',
                'document_subtype': 'special_call',
                'confidence': 0.5,
                'reasoning': 'JSON parsing failed, used fallback classification'
            }

# Example usage for SRPT document
def classify_srpt_document():
    """Classify the SRPT document"""
    classifier = DocumentClassifier()
    
    result = classifier.classify_document(
        document_title="SRPT - ET_AS_document_dated_03-08-2025.pdf"
    )
    
    return result