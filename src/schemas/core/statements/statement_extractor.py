"""
Statement Extraction from Documents

Extracts individual statements from document content using LLM analysis
"""

import json
import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .statement_core import Statement, EntityReference, TemporalType
from ..config.config_loader import get_config_loader
from ..documents.document_core import DocumentIdentifier
from .entity_resolution import EntityType, EntityValidator, ENTITY_DEFINITIONS
from datetime import date

class StatementExtractor:
    """
    Extracts individual statements from document content using LLM
    """
    
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.1):
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.entity_validator = EntityValidator(ENTITY_DEFINITIONS)
        self.config_loader = get_config_loader()
    
    def extract_statements_from_document(self, 
                                       document_content: str,
                                       document_id: DocumentIdentifier,
                                       document_date: date) -> List[Statement]:
        """
        Extract individual statements from document content
        
        This is the main method that processes a document and returns
        a list of Statement objects with entities, topics, and temporal references.
        """
        
        # Prepare context for LLM
        document_context = {
            "document_type": document_id.document_type.value,
            "document_subtype": document_id.document_subtype,
            "company": document_id.company_ticker,
            "document_date": document_date.isoformat(),
            "document_title": document_id.document_title or document_id.generate_document_title()
        }
        
        # Get valid entity types for LLM guidance
        valid_entity_types = [e.value for e in EntityType]
        
        # Extract statements using LLM
        extraction_result = self._extract_statements_with_llm(
            document_content, document_context, valid_entity_types
        )
        
        statements = []
        for stmt_data in extraction_result.get('statements', []):
            statement = self._create_statement_from_extraction(
                stmt_data, document_id, document_date
            )
            statements.append(statement)
        
        return statements
    
    def _create_statement_from_extraction(self, 
                                        stmt_data: Dict[str, Any],
                                        document_id: DocumentIdentifier,
                                        document_date: date) -> Statement:
        """
        Create Statement object from LLM extraction data
        """
        # Create base statement
        statement = Statement(
            reference_date=document_date,
            text=stmt_data.get('text', ''),
            speaker=stmt_data.get('speaker', ''),
            document_id=document_id.document_uuid,
            confidence=stmt_data.get('confidence', 0.0)
        )
        
        # Set statement type (using dynamic config)
        stmt_type = stmt_data.get('statement_type', 'guidance')
        valid_types = self.config_loader.get_active_statement_types()
        if stmt_type in valid_types:
            statement.statement_type = stmt_type
        else:
            # Default to first valid type if not recognized
            statement.statement_type = valid_types[0] if valid_types else 'guidance'
        
        # Set topics (using dynamic config)
        topics = stmt_data.get('topics', stmt_data.get('relevant_topics', []))
        valid_topics = self.config_loader.get_active_topic_categories()
        for topic_str in topics:
            if topic_str in valid_topics:
                statement.topics.append(topic_str)
            # Skip unrecognized topics
        
        # Add entities with proper type validation
        entities = stmt_data.get('entities', stmt_data.get('mentioned_entities', []))
        for entity_data in entities:
            # Handle multiple formats
            if isinstance(entity_data, str):
                entity_name = entity_data
                entity_type = "UNKNOWN"
                confidence = 0.7
            else:
                # Try different key names that LLM might use
                entity_name = (
                    entity_data.get('name') or 
                    entity_data.get('entity_name') or 
                    entity_data.get('entity') or 
                    str(entity_data)
                )
                entity_type = (
                    entity_data.get('type') or 
                    entity_data.get('entity_type') or 
                    'UNKNOWN'
                )
                confidence = entity_data.get('confidence', 0.7)
            
            # Validate entity against known entities and types
            validation_result = self.entity_validator.validate_entity_with_type(
                entity_name, entity_type, confidence
            )
            
            # Use validated entity type or fall back to classification
            final_entity_type = validation_result.get('entity_type', entity_type)
            
            statement.add_entity(
                entity_name=entity_name,
                entity_type=final_entity_type,
                confidence=confidence,
                reference_date=document_date.isoformat()
            )
        
        # Parse temporal expressions from statement text using LLM (now embedded in Statement)
        temporal_result = self._parse_temporal_reference(
            f"""Parse temporal expression from statement: "{statement.text}"
            Reference Date: {document_date.isoformat()}
            Return JSON with start_date, end_date, precision, confidence"""
        )
        
        # Embed temporal context directly in Statement
        statement.temporal_expression = statement.text  # The original expression
        statement.date_range_start = date.fromisoformat(temporal_result.get('start_date', document_date.isoformat()))
        statement.date_range_end = date.fromisoformat(temporal_result.get('end_date', document_date.isoformat()))
        statement.temporal_confidence = temporal_result.get('confidence', 0.7)
        statement.temporal_precision = temporal_result.get('precision', 'unknown')
        
        return statement
    
    def extract_statements_from_transcript(self, 
                                         transcript_content: str,
                                         document_id: DocumentIdentifier,
                                         document_date: date) -> List[Statement]:
        """
        Specialized extraction for company transcripts with speaker identification
        """
        
        # Enhanced context for transcripts
        document_context = {
            "document_type": "company_transcript",
            "document_subtype": document_id.document_subtype,
            "company": document_id.company_ticker,
            "document_date": document_date.isoformat(),
            "extraction_focus": "earnings_call_statements",
            "expected_speakers": ["CEO", "CFO", "CMO", "analysts"],
            "expected_topics": ["clinical_timeline", "safety_data", "guidance_updates"]
        }
        
        return self.extract_statements_from_document(
            transcript_content, document_id, document_date
        )
    
    def _extract_statements_with_llm(self, document_content: str, document_context: Dict[str, Any], 
                                   valid_entity_types: List[str] = None) -> Dict[str, Any]:
        """
        Extract individual statements from document content using LLM
        """
        entity_types_info = ""
        if valid_entity_types:
            entity_types_info = f"\n\nIMPORTANT: For entities, ONLY use these approved entity types: {valid_entity_types}\nChoose the most appropriate type from this list for each entity."
        
        system_message = SystemMessage(content=f"""
        You are a statement extraction specialist for financial transcripts. 
        Extract individual meaningful statements from the document.
        
        Document Context: {json.dumps(document_context)}
        {entity_types_info}
        
        For each statement, identify:
        - The exact text of the statement
        - The speaker (if identifiable)
        - Statement type (guidance, clarification, etc.)
        - Relevant topics (clinical_timeline, safety_data, etc.)
        - Mentioned entities (drugs, trials, people, companies)
        - Confidence in the extraction (0.0-1.0)
        
        Return valid JSON with 'statements' array containing statement objects.
        Focus on statements that contain substantive information relevant to investment decisions.
        """)
        
        human_message = HumanMessage(content=f"Extract statements from:\n\n{document_content}")
        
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
            print(f"JSON parsing error in statement extraction: {e}")
            print(f"Raw response: {response.content}")
            # Return fallback response
            return {'statements': []}
    
    def _parse_temporal_reference(self, prompt: str) -> Dict[str, Any]:
        """
        Parse temporal expressions using LLM
        """
        system_message = SystemMessage(content="""
        You are a temporal expression parser for financial documents. 
        Parse temporal expressions into structured date ranges.
        
        Always return valid JSON with:
        - start_date: ISO format YYYY-MM-DD
        - end_date: ISO format YYYY-MM-DD
        - precision: descriptive string (e.g. "half_quarter", "mid_month", "early_summer")
        - confidence: float 0.0-1.0
        
        Be conservative with confidence scores. Use context clues and common business patterns.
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
            print(f"JSON parsing error in temporal parsing: {e}")
            print(f"Raw response: {response.content}")
            # Return fallback temporal response
            from datetime import date
            today = date.today().isoformat()
            return {
                'start_date': today,
                'end_date': today,
                'precision': 'unknown',
                'confidence': 0.1
            }

def extract_srpt_statements():
    """
    Example: Extract statements from SRPT document
    """
    from .document_core import DocumentType, TranscriptSubType
    
    # Example document setup
    doc_id = DocumentIdentifier(
        company_ticker="SRPT",
        document_year=2025,
        document_quarter=1,
        document_type=DocumentType.COMPANY_TRANSCRIPT,
        document_subtype=TranscriptSubType.SPECIAL_CALL.value,
        publication_date=date(2025, 3, 8)
    )
    
    # Example content (would come from PDF parsing)
    sample_content = """
    Doug Ingram: This event occurred about a month ago in a trial that was otherwise completed. 
    We want to clarify the safety profile and provide updated guidance on our timeline.
    
    Analyst: Can you provide more details on the patient population affected?
    
    Doug Ingram: The event was isolated and we don't expect it to impact our regulatory timeline.
    """
    
    extractor = StatementExtractor()
    statements = extractor.extract_statements_from_transcript(
        sample_content, doc_id, date(2025, 3, 8)
    )
    
    print(f"Extracted {len(statements)} statements:")
    for stmt in statements:
        print(f"- Speaker: {stmt.speaker}")
        print(f"- Text: {stmt.text[:100]}...")
        print(f"- Topics: {stmt.topics}")
        print(f"- Entities: {len(stmt.entities)}")
        print("---")
    
    return statements

if __name__ == "__main__":
    extract_srpt_statements()