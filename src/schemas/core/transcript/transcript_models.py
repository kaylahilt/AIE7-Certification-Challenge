"""
Data models for transcript processing

Core data structures and Pydantic models for LLM-based transcript analysis.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from langchain_core.pydantic_v1 import BaseModel, Field


# Pydantic models for structured LLM outputs
class TranscriptMetadataModel(BaseModel):
    """Pydantic model for transcript metadata extraction"""
    date: str = Field(description="Date in YYYY-MM-DD format")
    call_type: str = Field(description="Type of call: earnings, special, conference, or analyst")
    quarter_reported: str = Field(description="Quarter being reported (e.g., Q4_2024)")


class ParticipantsModel(BaseModel):
    """Pydantic model for participant extraction"""
    executives: List[str] = Field(description="List of executive names")
    analysts: List[str] = Field(description="List of analyst names")


class TopicAnalysisModel(BaseModel):
    """Pydantic model for dynamic topic analysis"""
    primary_category: str = Field(description="Primary biotech category: clinical, regulatory, commercial, financial, operations, partnerships, or competitive")
    specific_topics: List[str] = Field(description="Specific topics within the category (e.g., 'drug_launch', 'fda_approval', 'revenue_guidance')")
    relevance_score: float = Field(description="Relevance score from 0.0 to 1.0")


class ContentChunkModel(BaseModel):
    """Pydantic model for intelligent content chunking"""
    chunks: List[Dict[str, Any]] = Field(description="List of content chunks with metadata")


class SpeakerChunkModel(BaseModel):
    """Pydantic model for speaker-based chunking"""
    speaker_name: str = Field(description="Name of the speaker (e.g., 'Doug Ingram', 'Mary Jenkins', 'Analyst')")
    speaker_role: str = Field(description="Role: 'executive', 'analyst', 'operator', or 'unknown'")
    content_chunks: List[str] = Field(description="List of natural content chunks from this speaker")


class QAExchangeModel(BaseModel):
    """Pydantic model for Q&A exchange identification"""
    exchanges: List[Dict[str, str]] = Field(description="List of Q&A exchanges with question, answer, and analyst info")


class SectionClassificationModel(BaseModel):
    """Pydantic model for section type classification"""
    section_type: str = Field(description="Section type: executive_summary, participants, prepared_remarks, or qa_section")


class SpeakerIdentificationModel(BaseModel):
    """Pydantic model for speaker identification"""
    speaker_name: str = Field(description="Identified speaker name")
    speaker_type: str = Field(description="Speaker type: executive, analyst, or operator")


@dataclass
class TranscriptChunk:
    """
    Structured transcript chunk with rich metadata for investment research
    """
    text: str
    chunk_id: str
    document_id: str
    chunk_index: int
    section_type: str  # "executive_summary", "participants", "prepared_remarks", "qa_exchange"
    speaker: Optional[str] = None  # CEO, CFO, Analyst name
    exchange_type: Optional[str] = None  # "question", "answer" for Q&A sections
    date: Optional[str] = None
    quarter: Optional[str] = None
    call_type: Optional[str] = None  # "earnings", "special", "conference"
    topic_analysis: List[Dict[str, Any]] = None  # Dynamic topic analysis results
    
    def __post_init__(self):
        if self.topic_analysis is None:
            self.topic_analysis = []


@dataclass 
class TranscriptMetadata:
    """
    Document-level metadata extracted from transcript
    """
    document_id: str
    company: str
    date: datetime
    quarter: str
    call_type: str  # earnings, special, conference, analyst
    participants: Dict[str, List[str]]  # {"executives": [...], "analysts": [...]}
    total_pages: int
    total_chunks: int


# High-level biotech categories for all companies
BIOTECH_CATEGORIES = {
    'clinical': 'Clinical trials, drug development, efficacy data, safety profiles',
    'regulatory': 'FDA interactions, approvals, regulatory strategy, compliance',
    'commercial': 'Product launches, sales strategy, market access, pricing',
    'financial': 'Revenue, guidance, expenses, cash flow, funding',
    'operations': 'Manufacturing, supply chain, organizational changes',
    'partnerships': 'Collaborations, licensing, business development deals',
    'competitive': 'Market positioning, competitive landscape, threats'
}