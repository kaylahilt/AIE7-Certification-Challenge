"""
Annotation module for human-in-the-loop labeling with Prodigy
"""

from .prodigy_recipes import (
    add_statement_validation_task,
    add_entity_classification_task,
    get_pending_statement_tasks,
    get_pending_entity_tasks,
    init_hitl_database
)

__all__ = [
    'add_statement_validation_task',
    'add_entity_classification_task', 
    'get_pending_statement_tasks',
    'get_pending_entity_tasks',
    'init_hitl_database'
]