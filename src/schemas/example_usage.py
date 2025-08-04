"""
Example Usage of the Cleaned-Up Schema System

Demonstrates SRPT document processing with the new architecture
"""

from datetime import date
from .core.document_core import DocumentIdentifier, DocumentType, TranscriptSubType, DocumentClassifier
from .core.statement_core import Statement, StatementType, TopicCategory, EntityReference, TemporalType
from .core.entity_resolution import ENTITY_DEFINITIONS, EntityValidator, setup_srp9003_evolution
from .core.llm_client import get_llm_client

def process_srpt_document():
    """
    Example: Process SRPT special call document end-to-end
    """
    
    # 1. DOCUMENT IDENTIFICATION
    doc_id = DocumentIdentifier(
        company_ticker="SRPT",
        document_year=2025,
        document_quarter=1,
        document_type=DocumentType.COMPANY_TRANSCRIPT,
        document_subtype=TranscriptSubType.SPECIAL_CALL.value,
        publication_date=date(2025, 3, 8),
        file_path="data/raw/SRPT - ET_AS_document_dated_03-08-2025.pdf"
    )
    
    print(f"Document Title: {doc_id.generate_document_title()}")
    # Output: "SRPT - Transcript - Special Call - 2025Q1"
    
    # 2. TEMPORAL PARSING (now handled directly by LLM client)
    llm_client = get_llm_client()
    temporal_result = llm_client.parse_temporal_reference(
        """Parse this temporal expression into a date range:
        Expression: "about a month ago"
        Reference Date: 2025-03-08
        Reference Year: 2025
        
        Return JSON with:
        - start_date: YYYY-MM-DD
        - end_date: YYYY-MM-DD  
        - precision: descriptive string
        - confidence: 0.0-1.0"""
    )
    
    # 3. ENTITY RESOLUTION WITH TEMPORAL CONTEXT
    entity_resolver = setup_srp9003_evolution()
    entity_validator = EntityValidator(ENTITY_DEFINITIONS)
    
    # Resolve entities as they were known at the time of the statement
    resolved_entity = entity_resolver.resolve_entity("SRP-9003", date(2025, 3, 8))
    print(f"SRP-9003 in March 2025: {resolved_entity.primary_name}")
    
    # 4. STATEMENT CREATION
    statement = Statement(
        text="This event occurred about a month ago in a trial that was otherwise completed",
        speaker="Doug_Ingram",  # Will be converted to entity reference
        document_id=doc_id.document_uuid,
        confidence=0.95,
        statement_type=StatementType.CLARIFICATION,
        temporal_references=[temporal_ref.temporal_id]
    )
    
    # Add entities with temporal resolution
    statement.add_entity(
        entity_name="SRP-9003",
        entity_type="DRUG",
        confidence=0.90,
        entity_id="drug_001",
        reference_date=date(2025, 3, 8).isoformat()
    )
    
    # Validate entity references
    for entity_ref in statement.entities:
        validation_result = entity_validator.validate_entity_reference(
            entity_ref.entity_name, 
            entity_ref.confidence
        )
        if validation_result['needs_hitl']:
            print(f"HITL Required: {validation_result['hitl_reason']}")
    
    # Add topics (minimal set for now)
    statement.topics = [TopicCategory.SAFETY_DATA, TopicCategory.CLINICAL_TIMELINE]
    
    return {
        'document': doc_id,
        'statement': statement,
        'temporal_reference': temporal_ref,
        'entity_resolution': resolved_entity
    }

def demonstrate_entity_evolution():
    """
    Show how entity evolution works over time
    """
    resolver = setup_srp9003_evolution()
    
    # Test different time periods
    test_dates = [
        date(2021, 6, 1),   # Early development
        date(2023, 6, 1),   # Late development  
        date(2024, 8, 1)    # Post-acquisition
    ]
    
    for test_date in test_dates:
        entity = resolver.resolve_entity("SRP-9003", test_date)
        if entity:
            print(f"{test_date}: SRP-9003 → {entity.primary_name} ({entity.evolution_reason})")
    
    # Show complete timeline
    timeline = resolver.get_entity_timeline("drug_001")
    print("\nComplete Entity Evolution:")
    for snapshot in timeline:
        print(f"  {snapshot.valid_from} - {snapshot.valid_until or 'Present'}: {snapshot.primary_name}")

if __name__ == "__main__":
    print("=== SRPT Document Processing Example ===")
    result = process_srpt_document()
    
    print(f"\nStatement ID: {result['statement'].statement_id}")
    print(f"Entities: {len(result['statement'].entities)}")
    print(f"Topics: {[t.value for t in result['statement'].topics]}")
    print(f"Temporal References: {len(result['statement'].temporal_references)}")
    
    print("\n=== Entity Evolution Demo ===")
    demonstrate_entity_evolution()