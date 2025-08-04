"""
Production Schema System for AI Investment Analyst

Clean, focused architecture with organized subfolders for better maintainability.
"""

# Core data structures
from .core.statements.entity_resolution import (
    EntityType, 
    EntityEvolutionType, 
    EntitySnapshot, 
    TemporalEntityResolver,
    EntityDefinition,
    ENTITY_DEFINITIONS,
    EntityValidator
)

# Temporal types now embedded in Statement class
from .core.statements.statement_core import TemporalType

from .core.documents.document_core import (
    DocumentType,
    TranscriptSubType,
    DocumentIdentifier,
    DocumentClassifier
)

from .core.statements.statement_core import (
    TemporalType,
    EntityReference,
    Statement
)

from .core.config.config_loader import (
    ConfigurationLoader,
    get_config_loader
)

from .core.statements.statement_validation import (
    StatementValidator,
    get_statement_validator
)

# LLM functionality now embedded in core classes

# External integrations
from .integration.neo4j_integration import (
    TemporalGraphIntegration,
    INVESTMENT_QUERIES
)

from .integration.migration_hitl import (
    MigrationRiskLevel,
    MigrationStatus,
    SchemaChange,
    SchemaMigration,
    MigrationReviewSystem
)

# Workflow logic removed - statement_linking.py deleted

__all__ = [
    # Core Entity Resolution
    'EntityType', 'EntityEvolutionType', 'EntitySnapshot', 'TemporalEntityResolver',
    'EntityDefinition', 'ENTITY_DEFINITIONS', 'EntityValidator',
    
    # Core Temporal System (now embedded in Statement)
    'TemporalType',
    
    # Core Document System
    'DocumentType', 'TranscriptSubType', 'DocumentIdentifier', 'DocumentClassifier',
    
    # Core Statement System
    'TemporalType', 'EntityReference', 'Statement',
    
    # Configuration Management
    'ConfigurationLoader', 'get_config_loader',
    
    # Statement Validation
    'StatementValidator', 'get_statement_validator',
    
    # LLM functionality embedded in core classes
    
    # Neo4j Integration
    'TemporalGraphIntegration', 'INVESTMENT_QUERIES',
    
    # Migration System
    'MigrationRiskLevel', 'MigrationStatus', 'SchemaChange', 'SchemaMigration', 'MigrationReviewSystem'
]