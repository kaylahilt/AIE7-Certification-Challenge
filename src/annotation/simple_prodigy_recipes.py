"""
Simple Prodigy recipes for HITL annotation - clearer UI
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, List

try:
    from prodigy import recipe
    PRODIGY_AVAILABLE = True
except ImportError:
    print("Prodigy not available - HITL functionality disabled")
    PRODIGY_AVAILABLE = False
    def recipe(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

def get_database_path():
    """Get path to HITL database"""
    return Path("data/hitl_queue.db")

def get_pending_statements_simple():
    """Get pending statement validation tasks in simple format"""
    db_path = get_database_path()
    if not db_path.exists():
        return []
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, document_id, document_title, text_content, llm_extracted_statements
        FROM statement_validation 
        WHERE status = 'pending'
        ORDER BY created_at DESC
    """)
    
    tasks = []
    for row in cursor.fetchall():
        task_id, doc_id, doc_title, text_content, statements_json = row
        
        try:
            statements = json.loads(statements_json)
            
            # Create individual tasks for each statement
            for i, stmt in enumerate(statements):
                tasks.append({
                    'task_id': f"{task_id}_{i}",
                    'document_id': doc_id,
                    'document_title': doc_title,
                    'statement_index': i,
                    'statement_text': stmt.get('text', ''),
                    'speaker': stmt.get('speaker', 'Unknown'),
                    'confidence': stmt.get('confidence', 0.0),
                    'entities': stmt.get('entities', []),
                    'total_statements': len(statements)
                })
                
        except json.JSONDecodeError:
            continue
    
    conn.close()
    return tasks

@recipe(
    "simple-validate-statements",
    dataset=("Dataset to save annotations", "positional", None, str),
)
def simple_validate_statements(dataset: str):
    """
    Simple statement validation interface - one statement at a time
    """
    
    def make_tasks():
        """Generate simple statement validation tasks"""
        pending_statements = get_pending_statements_simple()
        
        for stmt_task in pending_statements:
            # Create a clear task for each statement
            yield {
                "text": stmt_task['statement_text'],
                "meta": {
                    "task_id": stmt_task['task_id'],
                    "document_title": stmt_task['document_title'],
                    "statement_index": stmt_task['statement_index'] + 1,
                    "total_statements": stmt_task['total_statements'],
                    "speaker": stmt_task['speaker'],
                    "confidence": f"{stmt_task['confidence']:.2f}",
                    "entity_count": len(stmt_task['entities'])
                },
                "html": f"""
                <div style="padding: 20px; background: #f8f9fa; border-radius: 8px; margin: 10px 0;">
                    <h3 style="color: #2c3e50; margin-bottom: 15px;">
                        📄 {stmt_task['document_title']}
                    </h3>
                    <p style="color: #7f8c8d; margin-bottom: 10px;">
                        Statement {stmt_task['statement_index']} of {stmt_task['total_statements']}
                    </p>
                    <div style="background: white; padding: 15px; border-radius: 5px; margin: 10px 0; border-left: 4px solid #3498db;">
                        <p style="font-size: 16px; line-height: 1.5; margin-bottom: 10px;">
                            "{stmt_task['statement_text']}"
                        </p>
                    </div>
                    <div style="display: flex; gap: 20px; margin-top: 15px; color: #6c757d; font-size: 14px;">
                        <span><strong>Speaker:</strong> {stmt_task['speaker']}</span>
                        <span><strong>Confidence:</strong> {stmt_task['confidence']:.2f}</span>
                        <span><strong>Entities:</strong> {len(stmt_task['entities'])}</span>
                    </div>
                </div>
                """,
                "options": [
                    {"id": "accept", "text": "✅ Accept - This is a good statement"},
                    {"id": "reject", "text": "❌ Reject - This is not a valid statement"},
                    {"id": "needs_edit", "text": "✏️ Needs editing - Close but needs changes"},
                    {"id": "unclear", "text": "❓ Unclear - Need more context"}
                ]
            }
    
    return {
        "dataset": dataset,
        "view_id": "choice",
        "stream": make_tasks(),
        "config": {
            "choice_style": "multiple",
            "choice_auto_accept": False
        }
    }

@recipe(
    "simple-classify-entities", 
    dataset=("Dataset to save annotations", "positional", None, str),
)
def simple_classify_entities(dataset: str):
    """
    Simple entity classification interface
    """
    
    def make_tasks():
        """Generate simple entity classification tasks"""
        db_path = get_database_path()
        if not db_path.exists():
            return
        
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, entity_name, predicted_type, context_snippet, confidence
            FROM entity_classification 
            WHERE status = 'pending'
            ORDER BY created_at DESC
            LIMIT 50
        """)
        
        for row in cursor.fetchall():
            task_id, entity_name, predicted_type, context, confidence = row
            
            yield {
                "text": f"Entity: {entity_name}",
                "meta": {
                    "task_id": task_id,
                    "entity_name": entity_name,
                    "predicted_type": predicted_type or "UNKNOWN",
                    "confidence": confidence or 0.0,
                    "context": context or ""
                },
                "html": f"""
                <div style="padding: 20px; background: #f8f9fa; border-radius: 8px; margin: 10px 0;">
                    <h3 style="color: #2c3e50; margin-bottom: 15px;">
                        🏷️ Entity Classification
                    </h3>
                    <div style="background: white; padding: 15px; border-radius: 5px; margin: 10px 0; border-left: 4px solid #e74c3c;">
                        <h4 style="margin-bottom: 10px; color: #2c3e50;">Entity: "{entity_name}"</h4>
                        <p style="color: #7f8c8d; margin-bottom: 10px;">
                            Current Classification: <strong>{predicted_type or "UNKNOWN"}</strong>
                        </p>
                        <div style="background: #ecf0f1; padding: 10px; border-radius: 3px; font-style: italic;">
                            Context: "{context or 'No context available'}"
                        </div>
                    </div>
                </div>
                """,
                "options": [
                    {"id": "drug_asset", "text": "💊 Drug/Asset"},
                    {"id": "person", "text": "👤 Person"},
                    {"id": "org_company", "text": "🏢 Company"},
                    {"id": "org_regulator", "text": "🏛️ Regulator (FDA, EMA, etc.)"},
                    {"id": "disease", "text": "🦠 Disease/Condition"},
                    {"id": "study", "text": "🔬 Clinical Study/Trial"},
                    {"id": "location", "text": "📍 Location"},
                    {"id": "other", "text": "❓ Other/Unknown"}
                ]
            }
        
        conn.close()
    
    return {
        "dataset": dataset,
        "view_id": "choice",
        "stream": make_tasks(),
        "config": {
            "choice_style": "single",
            "choice_auto_accept": True
        }
    }