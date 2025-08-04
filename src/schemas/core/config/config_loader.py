"""
Configuration Loader for Dynamic YAML-Based Schema Management

Simple loader for statement attributes from unified YAML configuration
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List
import os

class ConfigurationLoader:
    """
    Loads and manages YAML configuration for statement attributes
    """
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self._config = None
        
    def load_config(self) -> Dict[str, Any]:
        """Load unified statement attributes configuration from YAML"""
        if self._config is None:
            config_path = self.config_dir / "statement_attributes.yaml"
            with open(config_path, 'r') as f:
                self._config = yaml.safe_load(f)
        return self._config
    
    def get_active_statement_types(self) -> List[str]:
        """Get list of currently active statement types"""
        config = self.load_config()
        return [stmt['name'] for stmt in config['active_statement_types']]
    
    def get_active_topic_categories(self) -> List[str]:
        """Get list of currently active topic categories"""
        config = self.load_config()
        active_topics = []
        for category_name, topics in config['active_topics'].items():
            for topic in topics:
                active_topics.append(topic['name'])
        return active_topics
    
    def get_validation_rules(self) -> Dict[str, Any]:
        """Get validation rules for statement processing"""
        config = self.load_config()
        return config.get('validation_rules', {})
    
    def should_require_human_review(self, confidence: float) -> bool:
        """Check if a confidence score requires human review"""
        rules = self.get_validation_rules()
        threshold = rules.get('require_human_review_below', 0.7)
        return confidence < threshold
    
    def can_auto_approve(self, confidence: float) -> bool:
        """Check if a confidence score can be auto-approved"""
        rules = self.get_validation_rules()
        threshold = rules.get('auto_approve_above', 0.9)
        return confidence >= threshold

# Global configuration loader instance
_config_loader = None

def get_config_loader() -> ConfigurationLoader:
    """Get shared configuration loader instance"""
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigurationLoader()
    return _config_loader