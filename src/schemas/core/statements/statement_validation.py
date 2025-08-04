"""
Statement Validation

Validates statement types and topics against YAML configuration
"""

from typing import Dict, Any, List
from ..config.config_loader import get_config_loader

class StatementValidator:
    """
    Validates statement attributes against YAML configuration
    """
    
    def __init__(self):
        self.config_loader = get_config_loader()
    
    def validate_statement_type(self, statement_type: str) -> Dict[str, Any]:
        """Validate if statement type is active and supported"""
        active_types = self.config_loader.get_active_statement_types()
        
        if statement_type in active_types:
            return {
                'valid': True,
                'statement_type': statement_type,
                'needs_hitl': False
            }
        else:
            return {
                'valid': False,
                'statement_type': statement_type,
                'needs_hitl': True,
                'reason': f'Statement type "{statement_type}" not in active configuration'
            }
    
    def validate_topic_category(self, topic: str) -> Dict[str, Any]:
        """Validate if topic category is active and supported"""
        active_topics = self.config_loader.get_active_topic_categories()
        
        if topic in active_topics:
            return {
                'valid': True,
                'topic': topic,
                'needs_hitl': False
            }
        else:
            return {
                'valid': False,
                'topic': topic,
                'needs_hitl': True,
                'reason': f'Topic "{topic}" not in active configuration'
            }
    
    def validate_statement(self, statement_type: str, topics: List[str], confidence: float) -> Dict[str, Any]:
        """Comprehensive statement validation"""
        validation_results = {
            'overall_valid': True,
            'statement_type_valid': True,
            'topics_valid': True,
            'confidence_valid': True,
            'needs_hitl': False,
            'issues': []
        }
        
        # Validate statement type
        type_result = self.validate_statement_type(statement_type)
        if not type_result['valid']:
            validation_results['statement_type_valid'] = False
            validation_results['overall_valid'] = False
            validation_results['needs_hitl'] = True
            validation_results['issues'].append(type_result['reason'])
        
        # Validate topics
        for topic in topics:
            topic_result = self.validate_topic_category(topic)
            if not topic_result['valid']:
                validation_results['topics_valid'] = False
                validation_results['overall_valid'] = False
                validation_results['needs_hitl'] = True
                validation_results['issues'].append(topic_result['reason'])
        
        # Validate confidence using config rules
        if self.config_loader.should_require_human_review(confidence):
            validation_results['confidence_valid'] = False
            validation_results['needs_hitl'] = True
            validation_results['issues'].append(f'Confidence {confidence} below review threshold')
        
        return validation_results

# Global validator instance
_statement_validator = None

def get_statement_validator() -> StatementValidator:
    """Get shared statement validator instance"""
    global _statement_validator
    if _statement_validator is None:
        _statement_validator = StatementValidator()
    return _statement_validator