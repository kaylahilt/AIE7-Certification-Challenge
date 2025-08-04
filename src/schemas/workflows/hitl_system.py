"""
Human-in-the-Loop (HITL) Workflow System

Handles low-confidence extractions, conflicting statements, and validation processes
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
import json

class HITLTaskType(Enum):
    LOW_CONFIDENCE_EXTRACTION = "low_confidence_extraction"
    CONFLICTING_STATEMENTS = "conflicting_statements" 
    ENTITY_RELATIONSHIP_VALIDATION = "entity_relationship_validation"
    TEMPORAL_REFERENCE_CLARIFICATION = "temporal_reference_clarification"
    ENTITY_ALIAS_CONFIRMATION = "entity_alias_confirmation"
    NEW_ENTITY_DISCOVERY = "new_entity_discovery"

class HITLStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"
    ESCALATED = "escalated"

@dataclass
class HITLTask:
    task_id: str
    task_type: HITLTaskType
    status: HITLStatus
    created_at: datetime
    assigned_to: Optional[str] = None
    completed_at: Optional[datetime] = None
    
    # Context about what needs validation
    source_document: str = ""
    source_text: str = ""
    extracted_data: Dict[str, Any] = None
    confidence_score: float = 0.0
    
    # For conflicting statements
    conflicting_items: List[Dict[str, Any]] = None
    
    # Human feedback
    human_decision: Optional[Dict[str, Any]] = None
    human_notes: str = ""
    
    # Learning feedback (improves future extractions)
    feedback_category: Optional[str] = None
    training_value: float = 0.0  # How valuable this is for model improvement

class HITLWorkflowManager:
    """
    Manages the complete HITL workflow from task creation to resolution
    """
    
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver
        self.confidence_threshold = 0.8
        self.conflict_threshold = 0.2  # If confidence difference < 0.2, flag for review
        
    # ========== TASK CREATION ==========
    
    def create_low_confidence_task(self, extraction_result: Dict[str, Any]) -> HITLTask:
        """Create task for low-confidence extractions"""
        
        task = HITLTask(
            task_id=f"hitl_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            task_type=HITLTaskType.LOW_CONFIDENCE_EXTRACTION,
            status=HITLStatus.PENDING,
            created_at=datetime.now(),
            source_document=extraction_result.get('document_id', ''),
            source_text=extraction_result.get('source_text', ''),
            extracted_data=extraction_result.get('extracted_entities', {}),
            confidence_score=extraction_result.get('confidence', 0.0)
        )
        
        # Store in Neo4j for tracking
        self._store_hitl_task(task)
        return task
    
    def create_conflict_resolution_task(self, conflicting_statements: List[Dict[str, Any]]) -> HITLTask:
        """Create task for resolving conflicting statements"""
        
        # Example conflicting statements:
        # Statement 1: "SRP-9003 targets LGMD 2E" (confidence: 0.75)
        # Statement 2: "SRP-9003 targets Duchenne" (confidence: 0.72) 
        # -> Low confidence difference triggers HITL review
        
        task = HITLTask(
            task_id=f"conflict_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            task_type=HITLTaskType.CONFLICTING_STATEMENTS,
            status=HITLStatus.PENDING,
            created_at=datetime.now(),
            conflicting_items=conflicting_statements,
            source_document=conflicting_statements[0].get('document_id', ''),
            confidence_score=min([s.get('confidence', 0) for s in conflicting_statements])
        )
        
        self._store_hitl_task(task)
        return task
    
    def create_entity_relationship_task(self, entity1: str, entity2: str, 
                                      proposed_relationship: str, confidence: float) -> HITLTask:
        """Create task for validating entity relationships (like your LGMD_2E -> COMPETES_WITH -> Duchenne example)"""
        
        task = HITLTask(
            task_id=f"rel_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            task_type=HITLTaskType.ENTITY_RELATIONSHIP_VALIDATION,
            status=HITLStatus.PENDING,
            created_at=datetime.now(),
            extracted_data={
                'entity1': entity1,
                'entity2': entity2,
                'relationship': proposed_relationship,
                'confidence': confidence
            },
            confidence_score=confidence
        )
        
        self._store_hitl_task(task)
        return task
    
    # ========== PRODIGY INTEGRATION ==========
    
    def generate_prodigy_tasks(self, pending_tasks: List[HITLTask]) -> List[Dict[str, Any]]:
        """
        Convert HITL tasks into Prodigy annotation format
        """
        prodigy_tasks = []
        
        for task in pending_tasks:
            if task.task_type == HITLTaskType.LOW_CONFIDENCE_EXTRACTION:
                prodigy_task = {
                    "text": task.source_text,
                    "meta": {
                        "task_id": task.task_id,
                        "document": task.source_document,
                        "extracted_entities": task.extracted_data,
                        "confidence": task.confidence_score
                    },
                    "spans": self._convert_entities_to_spans(task.extracted_data),
                    "_task_hash": hash(task.task_id),
                    "_input_hash": hash(task.source_text)
                }
                prodigy_tasks.append(prodigy_task)
                
            elif task.task_type == HITLTaskType.CONFLICTING_STATEMENTS:
                prodigy_task = {
                    "html": self._format_conflict_html(task.conflicting_items),
                    "meta": {
                        "task_id": task.task_id,
                        "conflict_type": "statement_conflict"
                    },
                    "options": [
                        {"id": "option_1", "text": task.conflicting_items[0]['text']},
                        {"id": "option_2", "text": task.conflicting_items[1]['text']},
                        {"id": "both_correct", "text": "Both statements are correct"},
                        {"id": "neither_correct", "text": "Neither statement is correct"},
                        {"id": "need_more_context", "text": "Need more context to decide"}
                    ]
                }
                prodigy_tasks.append(prodigy_task)
                
            elif task.task_type == HITLTaskType.ENTITY_RELATIONSHIP_VALIDATION:
                entity1 = task.extracted_data['entity1']
                entity2 = task.extracted_data['entity2']
                relationship = task.extracted_data['relationship']
                
                prodigy_task = {
                    "html": f"""
                    <div>
                        <h3>Validate Relationship</h3>
                        <p><strong>{entity1}</strong> {relationship} <strong>{entity2}</strong></p>
                        <p>Confidence: {task.confidence_score:.2f}</p>
                        <p>Source: {task.source_document}</p>
                    </div>
                    """,
                    "meta": {
                        "task_id": task.task_id,
                        "entity1": entity1,
                        "entity2": entity2,
                        "relationship": relationship
                    },
                    "options": [
                        {"id": "correct", "text": "Relationship is correct"},
                        {"id": "incorrect", "text": "Relationship is incorrect"},
                        {"id": "partial", "text": "Partially correct - needs refinement"},
                        {"id": "suggest_alternative", "text": "Suggest alternative relationship"}
                    ]
                }
                prodigy_tasks.append(prodigy_task)
        
        return prodigy_tasks
    
    # ========== CONFLICT RESOLUTION STRATEGIES ==========
    
    def handle_conflicting_statements(self, statements: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Handle conflicting statements based on confidence scores and context
        """
        
        # Sort by confidence
        sorted_statements = sorted(statements, key=lambda x: x.get('confidence', 0), reverse=True)
        highest_confidence = sorted_statements[0]
        confidence_gap = highest_confidence['confidence'] - sorted_statements[1]['confidence']
        
        if confidence_gap >= self.conflict_threshold:
            # Clear winner - use highest confidence statement
            return {
                "resolution": "automatic",
                "primary_statement": highest_confidence,
                "alternatives": sorted_statements[1:],
                "reason": f"Confidence gap of {confidence_gap:.2f} above threshold"
            }
        else:
            # Close confidence scores - requires human review
            hitl_task = self.create_conflict_resolution_task(statements)
            return {
                "resolution": "hitl_required",
                "hitl_task_id": hitl_task.task_id,
                "conflicting_statements": statements,
                "reason": f"Confidence gap of {confidence_gap:.2f} below threshold {self.conflict_threshold}"
            }
    
    def resolve_entity_alias_conflict(self, entity_name: str, potential_aliases: List[str]) -> Dict[str, Any]:
        """
        Handle cases where we're unsure if terms refer to the same entity
        
        Example: "SRP-9003" vs "bidridistrogene xeboparvovec" - are these the same?
        """
        
        # Check existing knowledge base first
        existing_aliases = self._get_known_aliases(entity_name)
        
        confirmed_aliases = []
        uncertain_aliases = []
        
        for alias in potential_aliases:
            if alias.lower() in [a.lower() for a in existing_aliases]:
                confirmed_aliases.append(alias)
            else:
                uncertain_aliases.append(alias)
        
        if uncertain_aliases:
            # Create HITL task for uncertain aliases
            task = HITLTask(
                task_id=f"alias_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                task_type=HITLTaskType.ENTITY_ALIAS_CONFIRMATION,
                status=HITLStatus.PENDING,
                created_at=datetime.now(),
                extracted_data={
                    'primary_entity': entity_name,
                    'uncertain_aliases': uncertain_aliases,
                    'confirmed_aliases': confirmed_aliases
                }
            )
            self._store_hitl_task(task)
            
            return {
                "confirmed_aliases": confirmed_aliases,
                "hitl_task_id": task.task_id,
                "requires_human_validation": True
            }
        else:
            return {
                "confirmed_aliases": confirmed_aliases,
                "requires_human_validation": False
            }
    
    # ========== FEEDBACK PROCESSING ==========
    
    def process_human_feedback(self, task_id: str, human_decision: Dict[str, Any], 
                             human_notes: str = "") -> Dict[str, Any]:
        """
        Process human feedback and update knowledge base
        """
        
        task = self._get_hitl_task(task_id)
        if not task:
            return {"error": "Task not found"}
        
        # Update task with human decision
        task.human_decision = human_decision
        task.human_notes = human_notes
        task.status = HITLStatus.COMPLETED
        task.completed_at = datetime.now()
        
        # Apply the human decision to the knowledge base
        if task.task_type == HITLTaskType.ENTITY_RELATIONSHIP_VALIDATION:
            self._apply_relationship_feedback(task)
        elif task.task_type == HITLTaskType.CONFLICTING_STATEMENTS:
            self._apply_conflict_resolution_feedback(task)
        elif task.task_type == HITLTaskType.ENTITY_ALIAS_CONFIRMATION:
            self._apply_alias_feedback(task)
        
        # Update task in Neo4j
        self._update_hitl_task(task)
        
        # Generate training data for model improvement
        training_example = self._generate_training_example(task)
        
        return {
            "status": "processed",
            "training_example": training_example,
            "knowledge_base_updates": self._get_kb_updates(task)
        }
    
    # ========== UTILITY METHODS ==========
    
    def _store_hitl_task(self, task: HITLTask):
        """Store HITL task in Neo4j"""
        with self.driver.session() as session:
            session.run("""
                CREATE (t:HITLTask {
                    task_id: $task_id,
                    task_type: $task_type,
                    status: $status,
                    created_at: datetime($created_at),
                    source_document: $source_document,
                    source_text: $source_text,
                    extracted_data: $extracted_data,
                    confidence_score: $confidence_score
                })
            """, 
                task_id=task.task_id,
                task_type=task.task_type.value,
                status=task.status.value,
                created_at=task.created_at.isoformat(),
                source_document=task.source_document,
                source_text=task.source_text,
                extracted_data=json.dumps(task.extracted_data or {}),
                confidence_score=task.confidence_score
            )
    
    def _get_hitl_task(self, task_id: str) -> Optional[HITLTask]:
        """Retrieve HITL task from Neo4j"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (t:HITLTask {task_id: $task_id})
                RETURN t
            """, task_id=task_id)
            
            record = result.single()
            if record:
                # Convert back to HITLTask object
                task_data = record['t']
                # Implementation would convert Neo4j node back to HITLTask
                pass
        return None  # Simplified for now
    
    def _convert_entities_to_spans(self, extracted_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert extracted entities to Prodigy span format"""
        # This would convert entity data to span annotations for Prodigy
        return []
    
    def _format_conflict_html(self, conflicting_items: List[Dict[str, Any]]) -> str:
        """Format conflicting statements as HTML for Prodigy interface"""
        html = "<div><h3>Conflicting Statements</h3>"
        for i, item in enumerate(conflicting_items, 1):
            html += f"<p><strong>Statement {i}:</strong> {item.get('text', '')}</p>"
            html += f"<p><em>Confidence: {item.get('confidence', 0):.2f}</em></p>"
        html += "</div>"
        return html
    
    def _get_known_aliases(self, entity_name: str) -> List[str]:
        """Get known aliases for an entity from knowledge base"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (e:Entity {name: $entity_name})-[:HAS_ALIAS]->(a:Alias)
                RETURN collect(a.name) as aliases
            """, entity_name=entity_name)
            
            record = result.single()
            return record['aliases'] if record else []
    
    def _apply_relationship_feedback(self, task: HITLTask):
        """Apply human feedback on entity relationships to knowledge base"""
        decision = task.human_decision.get('option')
        
        if decision == 'correct':
            # Confirm the relationship in the knowledge base
            self._confirm_relationship(task.extracted_data)
        elif decision == 'incorrect':
            # Remove or mark as incorrect
            self._reject_relationship(task.extracted_data)
        # Handle other cases...
    
    def _apply_conflict_resolution_feedback(self, task: HITLTask):
        """Apply human resolution of conflicting statements"""
        # Implementation would update knowledge base based on human choice
        pass
    
    def _apply_alias_feedback(self, task: HITLTask):
        """Apply human feedback on entity aliases"""
        # Implementation would update entity alias mappings
        pass
    
    def _generate_training_example(self, task: HITLTask) -> Dict[str, Any]:
        """Generate training example from human feedback for model improvement"""
        return {
            "input": task.source_text,
            "correct_output": task.human_decision,
            "feedback_type": task.task_type.value,
            "confidence_improvement": task.training_value
        }

# PRODIGY RECIPE INTEGRATION

def create_hitl_validation_recipe():
    """
    Prodigy recipe for HITL validation tasks
    
    Usage: python -m prodigy hitl-validate dataset_name --source hitl_tasks.jsonl
    """
    
    prodigy_recipe = """
import prodigy
from prodigy import recipe

@recipe("hitl-validate")
def hitl_validate(dataset, source):
    def get_stream():
        # Load HITL tasks from source
        with open(source, 'r') as f:
            for line in f:
                yield json.loads(line)
    
    def update_callback(answers):
        # Process human annotations
        for answer in answers:
            task_id = answer['meta']['task_id']
            human_decision = {
                'answer': answer['answer'],
                'options': answer.get('accept', [])
            }
            
            # Send feedback back to HITL system
            hitl_manager.process_human_feedback(
                task_id=task_id,
                human_decision=human_decision,
                human_notes=answer.get('notes', '')
            )
    
    return {
        "view_id": "choice",
        "dataset": dataset,
        "stream": get_stream(),
        "update": update_callback,
        "config": {
            "choice_style": "single",
            "choice_auto_accept": False
        }
    }
"""

    return prodigy_recipe

# EXAMPLE WORKFLOW

def example_hitl_workflow():
    """
    Example of complete HITL workflow for handling your specific scenario
    """
    
    # 1. LLM extracts relationship: LGMD_2E -> COMPETES_WITH -> Duchenne (confidence: 0.6)
    extraction_result = {
        'entity1': 'LGMD_2E',
        'entity2': 'Duchenne', 
        'relationship': 'COMPETES_WITH',
        'confidence': 0.6,
        'source_text': 'Both LGMD and Duchenne are muscular dystrophies affecting similar patient populations',
        'document_id': 'medical_review_article_123'
    }
    
    # 2. Low confidence triggers HITL task creation
    hitl_manager = HITLWorkflowManager(neo4j_driver=None)  # Would use real driver
    
    if extraction_result['confidence'] < hitl_manager.confidence_threshold:
        hitl_task = hitl_manager.create_entity_relationship_task(
            entity1=extraction_result['entity1'],
            entity2=extraction_result['entity2'], 
            proposed_relationship=extraction_result['relationship'],
            confidence=extraction_result['confidence']
        )
        
        print(f"Created HITL task: {hitl_task.task_id}")
        
        # 3. Human reviews via Prodigy and provides feedback
        human_feedback = {
            'option': 'incorrect',
            'suggested_relationship': 'RELATED_DISEASE_AREA',
            'explanation': 'LGMD and Duchenne are related diseases but do not compete - they are different conditions'
        }
        
        # 4. Process feedback and update knowledge base
        result = hitl_manager.process_human_feedback(
            task_id=hitl_task.task_id,
            human_decision=human_feedback,
            human_notes="These are related but distinct muscular dystrophies"
        )
        
        print(f"Processed feedback: {result}")

if __name__ == "__main__":
    example_hitl_workflow()