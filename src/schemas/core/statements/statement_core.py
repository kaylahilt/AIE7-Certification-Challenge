"""
Statement and Entity Reference System

Connects statements to entities with embedded temporal context
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from enum import Enum
import uuid

# Import config loader for dynamic statement types and topics
from ..config.config_loader import get_config_loader

# TEMPORAL ENUMS - Keep minimal for internal use
class TemporalType(Enum):
    EXACT_DATE = "exact_date"
    DATE_RANGE = "date_range" 
    APPROXIMATE = "approximate"
    RELATIVE = "relative"
    EVENT_BASED = "event_based"

# Statement types and topic categories now loaded dynamically from YAML config

@dataclass
class EntityReference:
    """
    Entity reference with connection to EntityType and validation
    """
    entity_name: str
    entity_id: Optional[str] = None  # Links to EntitySnapshot via entity_id
    entity_type: Optional[str] = None  # DRUG, INDICATION, CLINICAL_TRIAL, PERSON
    confidence: float = 0.0
    needs_validation: bool = False
    validation_reason: str = ""
    
    # Temporal context - which EntitySnapshot this refers to
    reference_date: Optional[str] = None  # Date when this reference was made
    resolved_primary_name: Optional[str] = None  # What entity was called at reference_date

@dataclass 
class Statement:
    """
    Core statement with entity and embedded temporal context
    """
    # EMBEDDED TEMPORAL CONTEXT (REQUIRED)
    # WHEN the statement was made (key requirement)
    reference_date: date
    
    # Required fields without defaults
    statement_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ""
    speaker: str = ""  # Will be converted to entity reference
    
    # DOCUMENT LINKAGE
    document_id: str = ""  # Links to DocumentIdentifier
    confidence: float = 0.0
    
    # WHAT the statement is about
    entities: List[EntityReference] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)  # Now string values from YAML
    statement_type: str = "guidance"  # Now string value from YAML
    
    # WHAT timeframe was being referenced  
    temporal_expression: str = ""  # Original language: "second half of Q2", "mid-next year"
    date_range_start: Optional[date] = None
    date_range_end: Optional[date] = None
    temporal_confidence: float = 0.0
    temporal_type: TemporalType = TemporalType.APPROXIMATE
    temporal_precision: str = ""  # Free-form: "half_quarter", "mid_month", "early_summer"
    
    # REALITY CHECK
    actual_date: Optional[date] = None
    
    # CHANGE TRACKING
    previous_statement_ids: List[str] = field(default_factory=list)
    change_type: Optional[str] = None
    change_confidence: float = 0.0
    
    def add_entity(self, entity_name: str, entity_type: str, confidence: float, 
                   entity_id: str = None, reference_date: str = None):
        """Add entity with full context"""
        entity_ref = EntityReference(
            entity_name=entity_name,
            entity_id=entity_id,
            entity_type=entity_type,
            confidence=confidence,
            needs_validation=confidence < 0.8,
            validation_reason="Low confidence entity extraction" if confidence < 0.8 else "",
            reference_date=reference_date
        )
        self.entities.append(entity_ref)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'statement_id': self.statement_id,
            'text': self.text,
            'speaker': self.speaker,
            'document_id': self.document_id,
            'confidence': self.confidence,
            'entities': [
                {
                    'entity_name': e.entity_name,
                    'entity_id': e.entity_id,
                    'entity_type': e.entity_type,
                    'confidence': e.confidence,
                    'needs_validation': e.needs_validation,
                    'reference_date': e.reference_date,
                    'resolved_primary_name': e.resolved_primary_name
                } for e in self.entities
            ],
            'topics': self.topics,  # Already strings
            'statement_type': self.statement_type,  # Already string
            # Embedded temporal context
            'reference_date': self.reference_date.isoformat(),
            'temporal_expression': self.temporal_expression,
            'date_range_start': self.date_range_start.isoformat() if self.date_range_start else None,
            'date_range_end': self.date_range_end.isoformat() if self.date_range_end else None,
            'temporal_confidence': self.temporal_confidence,
            'temporal_type': self.temporal_type.value,
            'temporal_precision': self.temporal_precision,
            'actual_date': self.actual_date.isoformat() if self.actual_date else None,
            # Change tracking
            'previous_statement_ids': self.previous_statement_ids,
            'change_type': self.change_type,
            'change_confidence': self.change_confidence
        }

# Person entity integration
def create_person_entity_reference(person_name: str, statement_date: str, role: str = "speaker") -> EntityReference:
    """Convert person name to entity reference with role context"""
    return EntityReference(
        entity_name=person_name,
        entity_type="PERSON",
        confidence=0.95,  # High confidence for named persons
        reference_date=statement_date,
        needs_validation=False
    )