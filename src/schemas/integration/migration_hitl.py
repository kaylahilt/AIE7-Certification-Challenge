"""
Schema Migration with Human-in-the-Loop Validation

Implements rigorous HITL review process for all Neo4j schema changes as requested
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import json

class MigrationRiskLevel(Enum):
    LOW = "low"           # Adding indexes, non-breaking additions
    MEDIUM = "medium"     # Property changes, relationship additions
    HIGH = "high"         # Node structure changes, constraint modifications
    CRITICAL = "critical" # Data loss potential, breaking changes

class MigrationStatus(Enum):
    PROPOSED = "proposed"              # Migration created, awaiting review
    UNDER_REVIEW = "under_review"      # Human reviewer analyzing migration
    APPROVED = "approved"              # Approved for execution with conditions
    REJECTED = "rejected"              # Rejected due to risks or issues
    IN_PROGRESS = "in_progress"        # Currently being executed
    COMPLETED = "completed"            # Successfully executed and verified
    ROLLED_BACK = "rolled_back"        # Execution failed, changes reverted

@dataclass
class SchemaChange:
    """
    Represents a single schema change operation
    """
    change_id: str
    change_type: str  # "add_constraint", "create_index", "modify_relationship", etc.
    description: str
    cypher_up: str    # Forward migration
    cypher_down: str  # Rollback migration
    
    # Risk assessment
    risk_level: MigrationRiskLevel
    risk_explanation: str
    potential_issues: List[str]
    
    # Impact analysis
    affected_nodes: List[str]
    affected_relationships: List[str]
    data_impact: str  # "none", "read_only", "data_modification", "potential_data_loss"
    
    # Testing requirements
    test_queries: List[str]
    validation_queries: List[str]

@dataclass 
class SchemaMigration:
    """
    Complete migration with multiple changes and comprehensive review
    """
    migration_id: str
    version: str  # e.g., "v1.2.0"
    title: str
    description: str
    changes: List[SchemaChange]
    
    # Review process
    status: MigrationStatus = MigrationStatus.PROPOSED
    proposed_by: str = ""
    proposed_at: datetime = None
    
    # HITL Review
    review_required: bool = True
    reviewer: str = ""
    review_notes: str = ""
    reviewed_at: Optional[datetime] = None
    approval_conditions: List[str] = None
    
    # Risk Assessment
    overall_risk_level: MigrationRiskLevel = MigrationRiskLevel.LOW
    risk_summary: str = ""
    mitigation_strategies: List[str] = None
    
    # Testing Plan
    test_plan: str = ""
    rollback_plan: str = ""
    success_criteria: List[str] = None
    
    # Execution
    executed_at: Optional[datetime] = None
    execution_notes: str = ""
    
    def __post_init__(self):
        if self.proposed_at is None:
            self.proposed_at = datetime.now()
        if self.approval_conditions is None:
            self.approval_conditions = []
        if self.mitigation_strategies is None:
            self.mitigation_strategies = []
        if self.success_criteria is None:
            self.success_criteria = []

class SchemaAnalyzer:
    """
    Analyzes proposed schema changes for risks and impacts
    """
    
    def __init__(self):
        self.risk_patterns = {
            # High-risk operations
            "DROP": MigrationRiskLevel.CRITICAL,
            "DELETE": MigrationRiskLevel.HIGH,
            "REMOVE": MigrationRiskLevel.HIGH,
            
            # Medium-risk operations  
            "ALTER": MigrationRiskLevel.MEDIUM,
            "MODIFY": MigrationRiskLevel.MEDIUM,
            "RENAME": MigrationRiskLevel.MEDIUM,
            
            # Low-risk operations
            "CREATE INDEX": MigrationRiskLevel.LOW,
            "CREATE CONSTRAINT": MigrationRiskLevel.MEDIUM,  # Can fail if data doesn't comply
            "ADD": MigrationRiskLevel.LOW
        }
    
    def analyze_cypher_query(self, cypher: str) -> Dict[str, Any]:
        """
        Analyze Cypher query for risk factors
        """
        cypher_upper = cypher.upper()
        
        # Determine risk level
        risk_level = MigrationRiskLevel.LOW
        risk_factors = []
        
        for pattern, level in self.risk_patterns.items():
            if pattern in cypher_upper:
                if level.value == "critical":
                    risk_level = MigrationRiskLevel.CRITICAL
                elif level.value == "high" and risk_level != MigrationRiskLevel.CRITICAL:
                    risk_level = MigrationRiskLevel.HIGH
                elif level.value == "medium" and risk_level == MigrationRiskLevel.LOW:
                    risk_level = MigrationRiskLevel.MEDIUM
                
                risk_factors.append(f"Contains {pattern} operation")
        
        # Extract affected entities
        affected_nodes = []
        affected_relationships = []
        
        # Simple pattern matching - in real implementation would use Cypher parsing
        if "(" in cypher and ":" in cypher:
            # Extract node labels
            import re
            node_pattern = r'\([^)]*:([A-Za-z_][A-Za-z0-9_]*)'
            nodes = re.findall(node_pattern, cypher)
            affected_nodes.extend(nodes)
        
        if "-[" in cypher and "]:" in cypher:
            # Extract relationship types
            rel_pattern = r'-\[[^]]*:([A-Za-z_][A-Za-z0-9_]*)'
            rels = re.findall(rel_pattern, cypher)
            affected_relationships.extend(rels)
        
        return {
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'affected_nodes': list(set(affected_nodes)),
            'affected_relationships': list(set(affected_relationships))
        }
    
    def analyze_schema_change(self, change: SchemaChange) -> Dict[str, Any]:
        """
        Comprehensive analysis of a schema change
        """
        up_analysis = self.analyze_cypher_query(change.cypher_up)
        down_analysis = self.analyze_cypher_query(change.cypher_down)
        
        # Combine analyses
        overall_risk = max(up_analysis['risk_level'], down_analysis['risk_level'], 
                          key=lambda x: ['low', 'medium', 'high', 'critical'].index(x.value))
        
        all_nodes = list(set(up_analysis['affected_nodes'] + down_analysis['affected_nodes']))
        all_rels = list(set(up_analysis['affected_relationships'] + down_analysis['affected_relationships']))
        
        # Generate recommendations
        recommendations = []
        if overall_risk == MigrationRiskLevel.CRITICAL:
            recommendations.append("CRITICAL: Requires backup before execution")
            recommendations.append("Consider staged rollout with rollback points")
            recommendations.append("Test extensively on copy of production data")
        elif overall_risk == MigrationRiskLevel.HIGH:
            recommendations.append("Test on staging environment first")
            recommendations.append("Prepare detailed rollback procedure")
        elif overall_risk == MigrationRiskLevel.MEDIUM:
            recommendations.append("Validate constraints with existing data")
            recommendations.append("Monitor performance impact")
        
        return {
            'risk_level': overall_risk,
            'affected_nodes': all_nodes,
            'affected_relationships': all_rels,
            'recommendations': recommendations,
            'risk_factors': up_analysis['risk_factors'] + down_analysis['risk_factors']
        }

class MigrationReviewSystem:
    """
    Manages the HITL review process for schema migrations
    """
    
    def __init__(self):
        self.analyzer = SchemaAnalyzer()
        self.pending_migrations: Dict[str, SchemaMigration] = {}
    
    def propose_migration(self, migration: SchemaMigration) -> Dict[str, Any]:
        """
        Propose a new migration and generate comprehensive review package
        """
        # Analyze each change
        change_analyses = []
        overall_risk = MigrationRiskLevel.LOW
        
        for change in migration.changes:
            analysis = self.analyzer.analyze_schema_change(change)
            change_analyses.append(analysis)
            
            # Update overall risk
            if analysis['risk_level'].value == 'critical':
                overall_risk = MigrationRiskLevel.CRITICAL
            elif analysis['risk_level'].value == 'high' and overall_risk != MigrationRiskLevel.CRITICAL:
                overall_risk = MigrationRiskLevel.HIGH
            elif analysis['risk_level'].value == 'medium' and overall_risk == MigrationRiskLevel.LOW:
                overall_risk = MigrationRiskLevel.MEDIUM
        
        # Update migration with analysis
        migration.overall_risk_level = overall_risk
        migration.status = MigrationStatus.UNDER_REVIEW
        
        # Generate review package
        review_package = self._generate_review_package(migration, change_analyses)
        
        # Store for tracking
        self.pending_migrations[migration.migration_id] = migration
        
        return {
            'migration_id': migration.migration_id,
            'status': 'under_review',
            'review_package': review_package,
            'overall_risk': overall_risk.value
        }
    
    def _generate_review_package(self, migration: SchemaMigration, 
                                analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive review package for human reviewer
        """
        # Collect all affected entities
        all_affected_nodes = set()
        all_affected_rels = set()
        all_recommendations = []
        
        for analysis in analyses:
            all_affected_nodes.update(analysis['affected_nodes'])
            all_affected_rels.update(analysis['affected_relationships'])
            all_recommendations.extend(analysis['recommendations'])
        
        # Generate impact summary
        impact_summary = {
            'nodes_affected': len(all_affected_nodes),
            'relationships_affected': len(all_affected_rels),
            'total_changes': len(migration.changes),
            'risk_level': migration.overall_risk_level.value
        }
        
        # Create detailed change breakdown
        change_breakdown = []
        for i, (change, analysis) in enumerate(zip(migration.changes, analyses)):
            change_breakdown.append({
                'change_number': i + 1,
                'description': change.description,
                'risk_level': analysis['risk_level'].value,
                'cypher_up': change.cypher_up,
                'cypher_down': change.cypher_down,
                'affected_entities': {
                    'nodes': analysis['affected_nodes'],
                    'relationships': analysis['affected_relationships']
                },
                'risk_factors': analysis['risk_factors'],
                'recommendations': analysis['recommendations']
            })
        
        return {
            'migration_overview': {
                'id': migration.migration_id,
                'version': migration.version,
                'title': migration.title,
                'description': migration.description,
                'proposed_by': migration.proposed_by,
                'proposed_at': migration.proposed_at.isoformat()
            },
            'impact_summary': impact_summary,
            'change_breakdown': change_breakdown,
            'overall_recommendations': list(set(all_recommendations)),
            'review_checklist': self._generate_review_checklist(migration),
            'test_plan': migration.test_plan,
            'rollback_plan': migration.rollback_plan
        }
    
    def _generate_review_checklist(self, migration: SchemaMigration) -> List[Dict[str, Any]]:
        """
        Generate checklist for human reviewer
        """
        checklist = [
            {
                'item': 'Review business justification for schema changes',
                'category': 'business',
                'required': True
            },
            {
                'item': 'Verify all affected entities are correctly identified',
                'category': 'technical',
                'required': True
            },
            {
                'item': 'Confirm rollback procedures are comprehensive',
                'category': 'safety',
                'required': True
            },
            {
                'item': 'Validate test coverage for all changes',
                'category': 'quality',
                'required': True
            }
        ]
        
        # Add risk-specific checklist items
        if migration.overall_risk_level == MigrationRiskLevel.CRITICAL:
            checklist.extend([
                {
                    'item': 'Confirm full database backup is available',
                    'category': 'safety',
                    'required': True
                },
                {
                    'item': 'Verify staging environment testing is complete',
                    'category': 'safety',
                    'required': True
                },
                {
                    'item': 'Confirm data migration scripts handle edge cases',
                    'category': 'technical',
                    'required': True
                }
            ])
        elif migration.overall_risk_level == MigrationRiskLevel.HIGH:
            checklist.extend([
                {
                    'item': 'Review performance impact on existing queries',
                    'category': 'performance',
                    'required': True
                },
                {
                    'item': 'Confirm constraint validation with existing data',
                    'category': 'technical',
                    'required': True
                }
            ])
        
        return checklist
    
    def submit_review(self, migration_id: str, reviewer: str, 
                     decision: str, notes: str, 
                     conditions: List[str] = None) -> Dict[str, Any]:
        """
        Submit human review decision
        """
        if migration_id not in self.pending_migrations:
            return {'error': 'Migration not found'}
        
        migration = self.pending_migrations[migration_id]
        migration.reviewer = reviewer
        migration.review_notes = notes
        migration.reviewed_at = datetime.now()
        
        if conditions:
            migration.approval_conditions = conditions
        
        if decision.lower() == 'approved':
            migration.status = MigrationStatus.APPROVED
        elif decision.lower() == 'rejected':
            migration.status = MigrationStatus.REJECTED
        else:
            return {'error': 'Decision must be "approved" or "rejected"'}
        
        return {
            'migration_id': migration_id,
            'status': migration.status.value,
            'reviewed_by': reviewer,
            'reviewed_at': migration.reviewed_at.isoformat(),
            'conditions': migration.approval_conditions
        }

# EXAMPLE MIGRATION PROPOSALS

def create_example_migration():
    """
    Example migration: Adding entity versioning support
    """
    
    # Individual schema changes
    add_version_constraint = SchemaChange(
        change_id="change_001",
        change_type="add_constraint",
        description="Add unique constraint on entity version",
        cypher_up="""
            CREATE CONSTRAINT entity_version IF NOT EXISTS 
            FOR (e:Entity) REQUIRE (e.id, e.version) IS UNIQUE
        """,
        cypher_down="""
            DROP CONSTRAINT entity_version IF EXISTS
        """,
        risk_level=MigrationRiskLevel.MEDIUM,
        risk_explanation="Constraint may fail if existing data has duplicates",
        potential_issues=[
            "Existing entities without version field will need migration",
            "Constraint validation may be slow on large datasets"
        ],
        affected_nodes=["Entity"],
        affected_relationships=[],
        data_impact="read_only",
        test_queries=[
            "MATCH (e:Entity) WHERE e.version IS NULL RETURN count(e)",
            "MATCH (e:Entity) RETURN e.id, e.version, count(*) GROUP BY e.id, e.version HAVING count(*) > 1"
        ],
        validation_queries=[
            "SHOW CONSTRAINTS YIELD name WHERE name = 'entity_version'"
        ]
    )
    
    add_version_field = SchemaChange(
        change_id="change_002",
        change_type="add_property",
        description="Add version field to existing entities",
        cypher_up="""
            MATCH (e:Entity) WHERE e.version IS NULL
            SET e.version = 1, e.created_at = datetime()
        """,
        cypher_down="""
            MATCH (e:Entity) 
            REMOVE e.version, e.created_at
        """,
        risk_level=MigrationRiskLevel.MEDIUM,
        risk_explanation="Modifies existing data, potential for large updates",
        potential_issues=[
            "Long-running operation on large datasets",
            "May lock entities during update"
        ],
        affected_nodes=["Entity"],
        affected_relationships=[],
        data_impact="data_modification",
        test_queries=[
            "MATCH (e:Entity) WHERE e.version IS NULL RETURN count(e)"
        ],
        validation_queries=[
            "MATCH (e:Entity) RETURN min(e.version), max(e.version), count(e)"
        ]
    )
    
    # Complete migration
    migration = SchemaMigration(
        migration_id="migration_v1_2_0",
        version="v1.2.0",
        title="Add Entity Versioning Support",
        description="Implements entity versioning to track entity evolution over time",
        changes=[add_version_constraint, add_version_field],
        proposed_by="system_architect",
        overall_risk_level=MigrationRiskLevel.MEDIUM,
        test_plan="""
        1. Test on copy of production data
        2. Verify constraint creation succeeds
        3. Validate all entities have version field
        4. Test entity creation/update workflows
        5. Verify performance impact on queries
        """,
        rollback_plan="""
        1. Remove version properties from entities
        2. Drop version constraint
        3. Verify entity queries work as before
        """,
        success_criteria=[
            "All entities have version field set to 1",
            "Unique constraint on (id, version) is active",
            "No performance degradation > 10% on entity queries",
            "Entity versioning workflows function correctly"
        ]
    )
    
    return migration

def example_review_process():
    """
    Example of complete review process
    """
    # Create review system
    review_system = MigrationReviewSystem()
    
    # Propose migration
    migration = create_example_migration()
    result = review_system.propose_migration(migration)
    
    print("=== MIGRATION REVIEW PACKAGE ===")
    print(json.dumps(result['review_package'], indent=2))
    
    # Simulate human review
    review_result = review_system.submit_review(
        migration_id=migration.migration_id,
        reviewer="kayla_hiltermann",
        decision="approved",
        notes="Migration looks good. Recommend testing on staging first.",
        conditions=[
            "Test on staging environment with production data copy",
            "Monitor query performance during rollout",
            "Have DBA standing by during execution"
        ]
    )
    
    print("\n=== REVIEW DECISION ===")
    print(json.dumps(review_result, indent=2))
    
    return review_system

if __name__ == "__main__":
    example_review_process()