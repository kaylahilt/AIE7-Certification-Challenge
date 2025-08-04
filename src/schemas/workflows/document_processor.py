"""
Document Processing Pipeline

Complete pipeline for ingesting documents, classifying them, extracting statements,
and validating entities with HITL support.
"""

import os
import re
from datetime import date
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

# PDF processing
import PyPDF2
import pdfplumber

# Core components
from ..core.documents.document_core import DocumentIdentifier, DocumentClassifier, DocumentType, TranscriptSubType
from ..core.statements.statement_extractor import StatementExtractor
from ..core.statements.statement_validation import StatementValidator
from ..core.statements.entity_resolution import EntityValidator, ENTITY_DEFINITIONS, EntityType
# LLM logic is now embedded in core classes

# Import HITL annotation system
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from annotation.prodigy_recipes import add_statement_validation_task, add_entity_classification_task


class DocumentProcessor:
    """
    Complete document processing pipeline
    """
    
    def __init__(self):
        self.classifier = DocumentClassifier()
        self.extractor = StatementExtractor()
        self.validator = StatementValidator()
        self.entity_validator = EntityValidator(ENTITY_DEFINITIONS)
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        """
        Complete document processing pipeline
        
        Returns:
        {
            'document_id': DocumentIdentifier,
            'statements': List[Statement],
            'validation_results': Dict,
            'hitl_required': List[Dict]  # Items requiring human review
        }
        """
        print(f"Processing document: {file_path}")
        
        # Step 1: Extract text from document
        document_text = self.extract_text_from_file(file_path)
        if not document_text:
            raise ValueError(f"Could not extract text from {file_path}")
        
        # Step 2: Classify document and create DocumentIdentifier
        document_id = self.classify_and_create_identifier(file_path, document_text)
        
        # Step 3: Extract statements from document
        statements = self.extractor.extract_statements_from_document(
            document_text, 
            document_id, 
            document_id.publication_date or date.today()
        )
        
        # Step 4: Validate statements and entities
        validation_results = self.validate_statements_and_entities(statements)
        
        # Step 5: Identify HITL requirements
        hitl_required = self.identify_hitl_requirements(statements, validation_results)
        
        # Step 6: Queue items for human review in Prodigy
        hitl_queued = self.queue_hitl_tasks(document_id, document_text, statements, validation_results)
        
        return {
            'document_id': document_id,
            'document_text': document_text,
            'statements': statements,
            'validation_results': validation_results,
            'hitl_required': hitl_required,
            'hitl_queued': hitl_queued
        }
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from various file formats (PDF, TXT, etc.)
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_path.suffix.lower() == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")
    
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """
        Extract text from PDF using pdfplumber for better results
        """
        try:
            text_content = []
            
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
            
            return "\n\n".join(text_content)
            
        except Exception as e:
            print(f"pdfplumber failed, trying PyPDF2: {e}")
            
            # Fallback to PyPDF2
            try:
                text_content = []
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text_content.append(page.extract_text())
                
                return "\n\n".join(text_content)
                
            except Exception as e2:
                print(f"PyPDF2 also failed: {e2}")
                return ""
    
    def classify_and_create_identifier(self, file_path: str, document_text: str) -> DocumentIdentifier:
        """
        Use LLM to classify document and create DocumentIdentifier
        """
        file_name = Path(file_path).name
        
        # Extract basic info from filename (e.g., "SRPT - ET_AS_document_dated_03-08-2025.pdf")
        company_ticker = self.extract_ticker_from_filename(file_name)
        document_date = self.extract_date_from_filename(file_name)
        
        # Classify document using LLM
        classification = self.classifier.classify_document(file_name, document_text)
        
        # Parse classification result
        document_type = None
        document_subtype = ""
        
        try:
            document_type = DocumentType(classification.get('document_type', ''))
        except ValueError:
            print(f"Unknown document type: {classification.get('document_type')}")
            # Will remain None, requiring HITL
        
        # Handle subtype based on document type
        if document_type == DocumentType.COMPANY_TRANSCRIPT:
            subtype_str = classification.get('document_subtype', '')
            try:
                # Validate it's a known transcript subtype
                TranscriptSubType(subtype_str)
                document_subtype = subtype_str
            except ValueError:
                print(f"Unknown transcript subtype: {subtype_str}")
                document_subtype = subtype_str  # Keep for HITL review
        else:
            document_subtype = classification.get('document_subtype', '')
        
        # Create DocumentIdentifier
        doc_id = DocumentIdentifier(
            company_ticker=company_ticker,
            document_type=document_type,
            document_subtype=document_subtype,
            publication_date=document_date,
            file_path=file_path,
            document_year=document_date.year if document_date else 0,
            document_quarter=self.get_quarter_from_date(document_date) if document_date else None
        )
        
        # Generate title if not provided
        if not doc_id.document_title:
            doc_id.document_title = doc_id.generate_document_title()
        
        return doc_id
    
    def extract_ticker_from_filename(self, filename: str) -> str:
        """Extract company ticker from filename"""
        # Look for pattern like "SRPT -" at the beginning
        match = re.match(r'^([A-Z]{2,5})\s*-', filename)
        if match:
            return match.group(1)
        return ""
    
    def extract_date_from_filename(self, filename: str) -> Optional[date]:
        """Extract date from filename"""
        # Look for patterns like "03-08-2025" or "2025-03-08"
        date_patterns = [
            r'(\d{2})-(\d{2})-(\d{4})',  # MM-DD-YYYY
            r'(\d{4})-(\d{2})-(\d{2})',  # YYYY-MM-DD
            r'(\d{1,2})/(\d{1,2})/(\d{4})',  # M/D/YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, filename)
            if match:
                try:
                    if len(match.group(1)) == 4:  # YYYY-MM-DD format
                        return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
                    else:  # MM-DD-YYYY or M/D/YYYY format
                        return date(int(match.group(3)), int(match.group(1)), int(match.group(2)))
                except ValueError:
                    continue
        
        return None
    
    def get_quarter_from_date(self, doc_date: date) -> int:
        """Get quarter from date"""
        return (doc_date.month - 1) // 3 + 1
    
    def validate_statements_and_entities(self, statements: List) -> Dict[str, Any]:
        """
        Validate each statement and its entities against known EntityTypes
        """
        validation_results = {
            'statement_validations': [],
            'entity_validations': [],
            'unknown_entities': [],
            'unauthorized_entity_types': []
        }
        
        for stmt in statements:
            # Validate statement structure
            stmt_validation = self.validator.validate_statement(
                stmt.statement_type, stmt.topics, stmt.confidence
            )
            validation_results['statement_validations'].append(stmt_validation)
            
            # Validate each entity in the statement
            for entity in stmt.entities:
                entity_validation = self.entity_validator.validate_entity_with_type(
                    entity.entity_name,
                    entity.entity_type,
                    entity.confidence
                )
                validation_results['entity_validations'].append(entity_validation)
                
                if entity_validation['status'] == 'unknown_entity':
                    validation_results['unknown_entities'].append(entity_validation)
                elif entity_validation['status'] == 'unauthorized_entity_type':
                    validation_results['unauthorized_entity_types'].append(entity_validation)
        
        return validation_results
    
    def identify_hitl_requirements(self, statements: List, validation_results: Dict) -> List[Dict[str, Any]]:
        """
        Identify items requiring Human-in-the-Loop review
        """
        hitl_items = []
        
        # Unknown entities require HITL
        for unknown_entity in validation_results['unknown_entities']:
            hitl_items.append({
                'type': 'unknown_entity',
                'entity_name': unknown_entity['entity_name'],
                'confidence': unknown_entity['confidence'],
                'reason': unknown_entity['hitl_reason'],
                'suggested_entity_type': 'UNKNOWN',
                'action_required': 'Define new entity or map to existing entity'
            })
        
        # Unauthorized entity types require HITL
        for unauthorized_type in validation_results['unauthorized_entity_types']:
            hitl_items.append({
                'type': 'unauthorized_entity_type',
                'entity_type': unauthorized_type['entity_type'],
                'reason': unauthorized_type['hitl_reason'],
                'action_required': 'Approve new EntityType or reclassify'
            })
        
        # Low confidence statements might need review
        for stmt in statements:
            if stmt.confidence < 0.7:
                hitl_items.append({
                    'type': 'low_confidence_statement',
                    'statement_text': stmt.text[:100] + "...",
                    'confidence': stmt.confidence,
                    'reason': f'Statement confidence {stmt.confidence} below threshold 0.7',
                    'action_required': 'Review statement extraction accuracy'
                })
        
        return hitl_items
    
    def update_entity_mappings_from_llm(self, statements: List) -> Dict[str, Any]:
        """
        Update entity types in statements to match EntityType enum using LLM
        """
        # Get list of valid EntityType values
        valid_entity_types = [e.value for e in EntityType]
        
        updated_entities = []
        
        for stmt in statements:
            for entity in stmt.entities:
                if entity.entity_type == "UNKNOWN" or entity.entity_type not in valid_entity_types:
                    # Use LLM to classify entity type
                    classification_prompt = f"""
                    Classify this entity into one of the approved EntityTypes:
                    
                    Entity: "{entity.entity_name}"
                    Context: "{stmt.text}"
                    
                    Available EntityTypes: {valid_entity_types}
                    
                    Return JSON with:
                    - entity_type: selected type from the list
                    - confidence: 0.0-1.0
                    - reasoning: brief explanation
                    
                    If no exact match, choose the closest semantic match.
                    """
                    
                    try:
                        # Use document classifier for entity classification as well
                        result = self.classifier.classify_document(classification_prompt)
                        new_type = result.get('entity_type')
                        
                        if new_type in valid_entity_types:
                            entity.entity_type = new_type
                            updated_entities.append({
                                'entity_name': entity.entity_name,
                                'old_type': 'UNKNOWN',
                                'new_type': new_type,
                                'confidence': result.get('confidence', 0.5)
                            })
                    except Exception as e:
                        print(f"Failed to classify entity {entity.entity_name}: {e}")
        
        return {'updated_entities': updated_entities}
    
    def queue_hitl_tasks(self, document_id: DocumentIdentifier, document_text: str, 
                        statements: List, validation_results: Dict) -> Dict[str, Any]:
        """
        Queue items for human-in-the-loop review in Prodigy
        """
        queued_tasks = {
            'statement_validation_tasks': 0,
            'entity_classification_tasks': 0
        }
        
        try:
            # Queue statement validation task
            # Convert statements to serializable format for LLM comparison
            llm_statements = []
            for stmt in statements:
                llm_statements.append({
                    'text': stmt.text,
                    'speaker': stmt.speaker,
                    'confidence': stmt.confidence,
                    'statement_type': stmt.statement_type,
                    'topics': stmt.topics
                })
            
            # Add statement validation task
            add_statement_validation_task(
                document_id=document_id.document_uuid,
                document_title=document_id.document_title or document_id.generate_document_title(),
                text_content=document_text[:5000],  # Limit text size for annotation UI
                llm_statements=llm_statements
            )
            queued_tasks['statement_validation_tasks'] = 1
            
            # Queue entity classification tasks for unknown or low-confidence entities
            for stmt in statements:
                for entity in stmt.entities:
                    # Queue entities that need human validation
                    if (entity.needs_validation or 
                        entity.confidence < 0.8 or 
                        entity.entity_type == "UNKNOWN"):
                        
                        add_entity_classification_task(
                            statement_id=stmt.statement_id,
                            statement_text=stmt.text,
                            entity_name=entity.entity_name,
                            llm_suggested_type=entity.entity_type,
                            context=f"Document: {document_id.document_title}, Speaker: {stmt.speaker}"
                        )
                        queued_tasks['entity_classification_tasks'] += 1
            
        except Exception as e:
            print(f"Warning: Failed to queue HITL tasks: {e}")
        
        return queued_tasks


def process_srpt_document():
    """
    Process the SRPT document as an example
    """
    processor = DocumentProcessor()
    
    # Process the SRPT document
    file_path = "data/raw/SRPT - ET_AS_document_dated_03-08-2025.pdf"
    
    try:
        result = processor.process_document(file_path)
        
        print(f"\n=== DOCUMENT PROCESSING RESULTS ===")
        print(f"Document Title: {result['document_id'].document_title}")
        print(f"Document Type: {result['document_id'].document_type}")
        print(f"Document Subtype: {result['document_id'].document_subtype}")
        print(f"Company: {result['document_id'].company_ticker}")
        print(f"Date: {result['document_id'].publication_date}")
        
        print(f"\n=== EXTRACTED STATEMENTS ===")
        print(f"Total statements: {len(result['statements'])}")
        
        for i, stmt in enumerate(result['statements'][:3]):  # Show first 3
            print(f"\nStatement {i+1}:")
            print(f"  Speaker: {stmt.speaker}")
            print(f"  Text: {stmt.text[:100]}...")
            print(f"  Confidence: {stmt.confidence}")
            print(f"  Topics: {[t.value for t in stmt.topics]}")
            print(f"  Entities: {len(stmt.entities)}")
        
        print(f"\n=== HITL REQUIREMENTS ===")
        print(f"Items requiring human review: {len(result['hitl_required'])}")
        
        for item in result['hitl_required'][:5]:  # Show first 5
            print(f"  - {item['type']}: {item.get('reason', 'No reason provided')}")
        
        return result
        
    except Exception as e:
        print(f"Error processing document: {e}")
        return None


if __name__ == "__main__":
    process_srpt_document()