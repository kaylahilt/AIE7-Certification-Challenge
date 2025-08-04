"""
Prodigy recipes for statement validation and entity annotation

Note: This module requires Prodigy to be installed separately.
Install with: pip install prodigy -f https://XXXX-XXXX-XXXX-XXXX@download.prodi.gy
"""

try:
    import prodigy
    from prodigy import recipe
    PRODIGY_AVAILABLE = True
except ImportError:
    print("Warning: Prodigy not installed. HITL queueing will work but annotation UI requires Prodigy.")
    PRODIGY_AVAILABLE = False
    
    # Mock recipe decorator for when Prodigy is not available
    def recipe(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
from typing import List, Dict, Any
import sqlite3
import json
from pathlib import Path

# Database for HITL queue
HITL_DB_PATH = Path("data/hitl_queue.db")

def init_hitl_database():
    """Initialize the HITL queue database"""
    HITL_DB_PATH.parent.mkdir(exist_ok=True)
    
    conn = sqlite3.connect(HITL_DB_PATH)
    cursor = conn.cursor()
    
    # Table for statement validation tasks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS statement_validation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT,
            document_title TEXT,
            text_content TEXT,
            llm_extracted_statements TEXT,  -- JSON array of statements
            status TEXT DEFAULT 'pending',  -- pending, completed, skipped
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            annotator TEXT,
            annotations TEXT  -- JSON of user annotations
        )
    """)
    
    # Table for entity classification tasks
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entity_classification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            statement_id TEXT,
            statement_text TEXT,
            entity_name TEXT,
            llm_suggested_type TEXT,
            context TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            annotator TEXT,
            validated_type TEXT,
            confidence REAL
        )
    """)
    
    conn.commit()
    conn.close()

def add_statement_validation_task(document_id: str, document_title: str, 
                                 text_content: str, llm_statements: List[Dict]):
    """Add a statement validation task to the queue"""
    init_hitl_database()
    
    conn = sqlite3.connect(HITL_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO statement_validation 
        (document_id, document_title, text_content, llm_extracted_statements)
        VALUES (?, ?, ?, ?)
    """, (document_id, document_title, text_content, json.dumps(llm_statements)))
    
    conn.commit()
    conn.close()

def add_entity_classification_task(statement_id: str, statement_text: str,
                                  entity_name: str, llm_suggested_type: str,
                                  context: str = ""):
    """Add an entity classification task to the queue"""
    init_hitl_database()
    
    conn = sqlite3.connect(HITL_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO entity_classification 
        (statement_id, statement_text, entity_name, llm_suggested_type, context)
        VALUES (?, ?, ?, ?, ?)
    """, (statement_id, statement_text, entity_name, llm_suggested_type, context))
    
    conn.commit()
    conn.close()

def get_pending_statement_tasks(limit: int = 10) -> List[Dict]:
    """Get pending statement validation tasks"""
    init_hitl_database()
    
    conn = sqlite3.connect(HITL_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, document_id, document_title, text_content, llm_extracted_statements
        FROM statement_validation 
        WHERE status = 'pending'
        ORDER BY created_at ASC
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            'id': row[0],
            'document_id': row[1],
            'document_title': row[2],
            'text_content': row[3],
            'llm_statements': json.loads(row[4])
        }
        for row in rows
    ]

def get_pending_entity_tasks(limit: int = 20) -> List[Dict]:
    """Get pending entity classification tasks"""
    init_hitl_database()
    
    conn = sqlite3.connect(HITL_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, statement_id, statement_text, entity_name, llm_suggested_type, context
        FROM entity_classification 
        WHERE status = 'pending'
        ORDER BY created_at ASC
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            'id': row[0],
            'statement_id': row[1],
            'statement_text': row[2],
            'entity_name': row[3],
            'llm_suggested_type': row[4],
            'context': row[5]
        }
        for row in rows
    ]

@recipe(
    "validate-statements",
    dataset=("Dataset to save annotations", "positional", None, str),
    view_id=("View ID", "option", "v", str, "blocks"),
)
def validate_statements(dataset: str, view_id: str = "blocks"):
    """
    Validate LLM-extracted statements from financial documents.
    
    Users will see the original document text with LLM-suggested statement boundaries
    and can accept, reject, or modify the statement extractions.
    """
    
    def make_tasks():
        """Generate tasks for statement validation"""
        pending_tasks = get_pending_statement_tasks()
        
        for task in pending_tasks:
            # Convert LLM statements to spans for highlighting
            spans = []
            for i, stmt in enumerate(task['llm_statements']):
                # Find the statement text in the document
                text_start = task['text_content'].find(stmt['text'])
                if text_start != -1:
                    spans.append({
                        "start": text_start,
                        "end": text_start + len(stmt['text']),
                        "label": f"STATEMENT_{i}",
                        "description": f"Speaker: {stmt.get('speaker', 'Unknown')}, "
                                      f"Confidence: {stmt.get('confidence', 0):.2f}"
                    })
            
            yield {
                "text": task['text_content'],
                "spans": spans,
                "meta": {
                    "task_id": task['id'],
                    "document_id": task['document_id'],
                    "document_title": task['document_title'],
                    "llm_statements": task['llm_statements']
                }
            }
    
    return {
        "dataset": dataset,
        "view_id": view_id,
        "stream": make_tasks(),
        "config": {
            "labels": [f"STATEMENT_{i}" for i in range(20)],  # Support up to 20 statements
            "blocks": [
                {"view_id": "spans_manual"},
                {"view_id": "text_input", "field_placeholder": "Comments about this document"}
            ]
        }
    }

@recipe(
    "classify-entities",
    dataset=("Dataset to save annotations", "positional", None, str),
)
def classify_entities(dataset: str):
    """
    Classify entities found in financial statements.
    
    Users will see individual entities in context and classify them according
    to our EntityType taxonomy.
    """
    
    # Import our entity types
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    
    try:
        from schemas.core.entity_resolution import EntityType
        entity_types = [e.value for e in EntityType]
    except ImportError:
        # Fallback entity types
        entity_types = [
            "person", "org_company", "org_regulator", "drug_asset", 
            "disease", "study", "event_clinical", "adverse_event"
        ]
    
    def make_tasks():
        """Generate tasks for entity classification"""
        pending_tasks = get_pending_entity_tasks()
        
        for task in pending_tasks:
            # Highlight the entity in the statement text
            entity_start = task['statement_text'].find(task['entity_name'])
            spans = []
            if entity_start != -1:
                spans.append({
                    "start": entity_start,
                    "end": entity_start + len(task['entity_name']),
                    "label": "ENTITY"
                })
            
            yield {
                "text": task['statement_text'],
                "spans": spans,
                "options": [{"id": et, "text": et.replace("_", " ").title()} for et in entity_types],
                "meta": {
                    "task_id": task['id'],
                    "entity_name": task['entity_name'],
                    "llm_suggested_type": task['llm_suggested_type'],
                    "statement_id": task['statement_id'],
                    "context": task['context']
                }
            }
    
    return {
        "dataset": dataset,
        "view_id": "choice",
        "stream": make_tasks(),
        "config": {
            "choice_style": "single",
            "choice_auto_accept": False
        }
    }

@recipe(
    "review-hitl",
    dataset=("Dataset to save annotations", "positional", None, str),
)
def review_hitl(dataset: str):
    """
    Review HITL queue status and manage annotation tasks
    """
    
    def make_tasks():
        # Get queue statistics
        init_hitl_database()
        conn = sqlite3.connect(HITL_DB_PATH)
        cursor = conn.cursor()
        
        # Statement validation stats
        cursor.execute("SELECT status, COUNT(*) FROM statement_validation GROUP BY status")
        stmt_stats = dict(cursor.fetchall())
        
        # Entity classification stats  
        cursor.execute("SELECT status, COUNT(*) FROM entity_classification GROUP BY status")
        entity_stats = dict(cursor.fetchall())
        
        conn.close()
        
        yield {
            "text": f"""
            HITL Queue Status:
            
            Statement Validation:
            - Pending: {stmt_stats.get('pending', 0)}
            - Completed: {stmt_stats.get('completed', 0)}
            - Skipped: {stmt_stats.get('skipped', 0)}
            
            Entity Classification:
            - Pending: {entity_stats.get('pending', 0)}
            - Completed: {entity_stats.get('completed', 0)}
            - Skipped: {entity_stats.get('skipped', 0)}
            
            Next Actions:
            1. Run 'prodigy validate-statements dataset_name' to review statements
            2. Run 'prodigy classify-entities dataset_name' to classify entities
            """,
            "meta": {"task_type": "summary"}
        }
    
    return {
        "dataset": dataset,
        "view_id": "text",
        "stream": make_tasks()
    }

# Initialize database on import
if __name__ != "__main__":
    init_hitl_database()