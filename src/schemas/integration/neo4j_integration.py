"""
Neo4j Integration with Embedded Temporal Context

Enforces temporal context requirements at the graph level
"""

from typing import Dict, Any, List
from ..core.statements.statement_core import Statement

class TemporalGraphIntegration:
    """
    Neo4j integration with embedded temporal context enforcement
    """
    
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
    
    def create_statement(self, statement: Statement):
        """
        Create statement in Neo4j with embedded temporal context
        """
        if not statement.reference_date:
            raise ValueError(f"Statement {statement.statement_id} MUST have a reference_date")
        
        with self.driver.session() as session:
            # Create statement node with embedded temporal context
            cypher = """
                CREATE (s:Statement {
                    id: $statement_id,
                    text: $text,
                    speaker: $speaker,
                    document_id: $document_id,
                    confidence: $confidence,
                    statement_type: $statement_type,
                    reference_date: date($reference_date),
                    temporal_expression: $temporal_expression,
                    date_range_start: date($date_range_start),
                    date_range_end: date($date_range_end),
                    temporal_confidence: $temporal_confidence,
                    temporal_type: $temporal_type,
                    temporal_precision: $temporal_precision,
                    actual_date: date($actual_date),
                    created_at: datetime()
                })
            """
            
            session.run(cypher, 
                statement_id=statement.statement_id,
                text=statement.text,
                speaker=statement.speaker,
                document_id=statement.document_id,
                confidence=statement.confidence,
                statement_type=statement.statement_type.value,
                reference_date=statement.reference_date.isoformat(),
                temporal_expression=statement.temporal_expression,
                date_range_start=statement.date_range_start.isoformat() if statement.date_range_start else None,
                date_range_end=statement.date_range_end.isoformat() if statement.date_range_end else None,
                temporal_confidence=statement.temporal_confidence,
                temporal_type=statement.temporal_type.value,
                temporal_precision=statement.temporal_precision,
                actual_date=statement.actual_date.isoformat() if statement.actual_date else None
            )
            
            # Link to entities
            for entity_ref in statement.entities:
                if entity_ref.entity_id:
                    session.run("""
                        MATCH (s:Statement {id: $statement_id})
                        MERGE (e:Entity {id: $entity_id, type: $entity_type})
                        CREATE (s)-[:MENTIONS {
                            confidence: $confidence,
                            reference_date: $reference_date,
                            resolved_name: $resolved_name
                        }]->(e)
                    """, 
                        statement_id=statement.statement_id,
                        entity_id=entity_ref.entity_id,
                        entity_type=entity_ref.entity_type,
                        confidence=entity_ref.confidence,
                        reference_date=entity_ref.reference_date,
                        resolved_name=entity_ref.resolved_primary_name
                    )
            
            # Link to topics
            for topic in statement.topics:
                session.run("""
                    MATCH (s:Statement {id: $statement_id})
                    MERGE (t:Topic {name: $topic_name})
                    CREATE (s)-[:ABOUT]->(t)
                """,
                    statement_id=statement.statement_id,
                    topic_name=topic.value
                )
    
# Temporal context is now embedded directly in Statement nodes

# ENHANCED QUERY EXAMPLES
INVESTMENT_QUERIES = {
    "patient_composition_phase2_phase3_lgmd": """
        // Your specific example: patient composition for phase 2/3 LGMD drugs
        MATCH (s:Statement)-[:MENTIONS]->(drug:Entity {type: 'DRUG'})
        MATCH (s)-[:MENTIONS]->(trial:Entity {type: 'CLINICAL_TRIAL'})
        MATCH (s)-[:ABOUT]->(topic:Topic)
        WHERE trial.phase IN ['Phase 2', 'Phase 3']
          AND drug.target_indication CONTAINS 'LGMD'
          AND topic.name IN ['patient_composition', 'demographics', 'disease_severity']
        RETURN s.text, drug.name, trial.name, trial.phase, topic.name
        ORDER BY trial.phase, drug.name
    """,
    
    "temporal_evolution_with_confidence": """
        // Timeline evolution with confidence tracking
        MATCH (current:Statement)-[:UPDATES*]->(previous:Statement)
        WHERE current.change_confidence > 0.7
        RETURN current.text, current.temporal_expression, previous.temporal_expression,
               duration.between(previous.reference_date, current.reference_date).days as evolution_days
        ORDER BY current.reference_date
    """,
    
    "person_timeline": """
        // All statements by Doug Ingram in temporal order
        MATCH (s:Statement)-[:MENTIONS]->(person:Entity {type: 'PERSON'})
        WHERE person.name CONTAINS 'Doug_Ingram'
        RETURN s.text, s.reference_date, s.document_id
        ORDER BY s.reference_date
    """,
    
    "entity_evolution_timeline": """
        // Track how SRP-9003 was referenced over time
        MATCH (s:Statement)-[m:MENTIONS]->(e:Entity {id: 'drug_001'})
        RETURN s.text, m.resolved_name, s.reference_date, m.confidence
        ORDER BY s.reference_date
    """
}