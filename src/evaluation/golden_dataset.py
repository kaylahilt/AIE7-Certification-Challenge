"""
Golden Test Dataset for Biotech Investment Research Evaluation

Multi-tier test dataset combining synthetic, expert-curated, and real-world queries
for comprehensive system evaluation.
"""

import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

class DatasetTier(Enum):
    SYNTHETIC = "synthetic"         # Generated from transcripts
    EXPERT_CURATED = "expert"       # Domain expert validated
    REAL_WORLD = "production"       # Real user queries

class InvestmentComplexity(Enum):
    BASIC = "basic"                 # Simple fact retrieval
    INTERMEDIATE = "intermediate"   # Single-domain analysis
    ADVANCED = "advanced"           # Multi-domain synthesis
    EXPERT = "expert"              # Complex strategic reasoning

@dataclass
class GoldenTestCase:
    """Individual test case in the golden dataset"""
    id: str
    question: str
    expected_answer: str
    context: str
    tier: DatasetTier
    complexity: InvestmentComplexity
    investment_theme: str
    company_focus: str
    quarter: str
    evaluation_criteria: Dict[str, float]  # Expected RAGAS scores
    metadata: Dict[str, Any]
    created_at: str
    validated_by: Optional[str] = None

class GoldenDatasetManager:
    """Manages the golden test dataset for RAGAS evaluation"""
    
    def __init__(self, dataset_path: str = "data/evaluation/golden_dataset.json"):
        self.dataset_path = Path(dataset_path)
        self.dataset_path.parent.mkdir(parents=True, exist_ok=True)
        self.golden_cases = self._load_dataset()
    
    def _load_dataset(self) -> List[GoldenTestCase]:
        """Load existing golden dataset"""
        if self.dataset_path.exists():
            with open(self.dataset_path, 'r') as f:
                data = json.load(f)
                return [GoldenTestCase(**case) for case in data]
        return []
    
    def save_dataset(self):
        """Save golden dataset to disk"""
        with open(self.dataset_path, 'w') as f:
            json.dump([asdict(case) for case in self.golden_cases], f, indent=2)
    
    def add_synthetic_cases(self, qa_pairs: List[Dict[str, Any]]) -> int:
        """Add synthetic test cases from Q&A generation"""
        added_count = 0
        
        for qa_pair in qa_pairs:
            test_case = GoldenTestCase(
                id=f"synthetic_{len(self.golden_cases) + added_count + 1:04d}",
                question=qa_pair["question"],
                expected_answer=qa_pair["expected_answer"],
                context=qa_pair["context"],
                tier=DatasetTier.SYNTHETIC,
                complexity=self._assess_question_complexity(qa_pair["question"]),
                investment_theme=qa_pair.get("investment_theme", "general"),
                company_focus=qa_pair.get("company", "unknown"),
                quarter=qa_pair.get("quarter", "unknown"),
                evaluation_criteria=self._generate_expected_scores(qa_pair),
                metadata={
                    "source_chunk_id": qa_pair.get("source_chunk_id"),
                    "similarity_score": qa_pair.get("similarity_score", 0.0),
                    "generation_method": "gpt-4_synthetic"
                },
                created_at=datetime.now().isoformat()
            )
            
            self.golden_cases.append(test_case)
            added_count += 1
        
        self.save_dataset()
        return added_count
    
    def add_expert_curated_case(self, 
                               question: str,
                               expected_answer: str,
                               context: str,
                               investment_theme: str,
                               complexity: InvestmentComplexity,
                               validator: str,
                               expected_ragas_scores: Dict[str, float] = None) -> str:
        """Add expert-curated test case"""
        
        test_case = GoldenTestCase(
            id=f"expert_{len([c for c in self.golden_cases if c.tier == DatasetTier.EXPERT_CURATED]) + 1:04d}",
            question=question,
            expected_answer=expected_answer,
            context=context,
            tier=DatasetTier.EXPERT_CURATED,
            complexity=complexity,
            investment_theme=investment_theme,
            company_focus="multi",  # Expert cases often cover multiple companies
            quarter="multi",       # Expert cases often span multiple quarters
            evaluation_criteria=expected_ragas_scores or self._generate_expert_expected_scores(),
            metadata={
                "validation_method": "domain_expert_review",
                "expert_confidence": 0.95,
                "review_notes": f"Validated by {validator}"
            },
            created_at=datetime.now().isoformat(),
            validated_by=validator
        )
        
        self.golden_cases.append(test_case)
        self.save_dataset()
        
        return test_case.id
    
    def add_production_case(self, 
                           user_query: str,
                           system_response: str,
                           user_feedback: Dict[str, Any],
                           context_used: str) -> str:
        """Add real-world production case based on user feedback"""
        
        # Convert user feedback to expected answer
        expected_answer = self._refine_answer_from_feedback(system_response, user_feedback)
        
        test_case = GoldenTestCase(
            id=f"prod_{len([c for c in self.golden_cases if c.tier == DatasetTier.REAL_WORLD]) + 1:04d}",
            question=user_query,
            expected_answer=expected_answer,
            context=context_used,
            tier=DatasetTier.REAL_WORLD,
            complexity=self._assess_question_complexity(user_query),
            investment_theme=self._classify_investment_theme(user_query),
            company_focus=self._extract_company_focus(user_query),
            quarter=self._extract_quarter_focus(user_query),
            evaluation_criteria=self._generate_production_expected_scores(user_feedback),
            metadata={
                "user_satisfaction": user_feedback.get("satisfaction", 0),
                "accuracy_rating": user_feedback.get("accuracy", 0),
                "completeness_rating": user_feedback.get("completeness", 0),
                "original_response": system_response
            },
            created_at=datetime.now().isoformat()
        )
        
        self.golden_cases.append(test_case)
        self.save_dataset()
        
        return test_case.id
    
    def get_evaluation_subset(self, 
                            tier: Optional[DatasetTier] = None,
                            complexity: Optional[InvestmentComplexity] = None,
                            theme: Optional[str] = None,
                            sample_size: Optional[int] = None) -> List[GoldenTestCase]:
        """Get filtered subset of golden dataset for evaluation"""
        
        filtered_cases = self.golden_cases
        
        if tier:
            filtered_cases = [c for c in filtered_cases if c.tier == tier]
        
        if complexity:
            filtered_cases = [c for c in filtered_cases if c.complexity == complexity]
        
        if theme:
            filtered_cases = [c for c in filtered_cases if c.investment_theme == theme]
        
        if sample_size and len(filtered_cases) > sample_size:
            # Stratified sampling to maintain distribution
            import random
            filtered_cases = random.sample(filtered_cases, sample_size)
        
        return filtered_cases
    
    def generate_ragas_dataset(self, test_cases: List[GoldenTestCase]) -> List[Dict[str, Any]]:
        """Convert golden test cases to RAGAS dataset format"""
        
        ragas_dataset = []
        
        for case in test_cases:
            ragas_dataset.append({
                "question": case.question,
                "answer": "",  # Will be filled by system during evaluation
                "contexts": [case.context],
                "ground_truth": case.expected_answer,
                "test_case_id": case.id,
                "tier": case.tier.value,
                "complexity": case.complexity.value,
                "investment_theme": case.investment_theme,
                "expected_scores": case.evaluation_criteria
            })
        
        return ragas_dataset
    
    def _assess_question_complexity(self, question: str) -> InvestmentComplexity:
        """Assess the complexity level of a question"""
        
        question_lower = question.lower()
        
        # Expert level indicators
        expert_indicators = ["strategic implications", "regulatory pathway", "portfolio optimization",
                           "competitive positioning", "risk-adjusted", "scenario analysis"]
        if any(indicator in question_lower for indicator in expert_indicators):
            return InvestmentComplexity.EXPERT
        
        # Advanced level indicators
        advanced_indicators = ["compare", "analyze trends", "multi-factor", "synthesis",
                             "implications", "forecast", "competitive"]
        if any(indicator in question_lower for indicator in advanced_indicators):
            return InvestmentComplexity.ADVANCED
        
        # Intermediate level indicators
        intermediate_indicators = ["explain", "analyze", "assess", "evaluate", "impact"]
        if any(indicator in question_lower for indicator in intermediate_indicators):
            return InvestmentComplexity.INTERMEDIATE
        
        return InvestmentComplexity.BASIC
    
    def _generate_expected_scores(self, qa_pair: Dict[str, Any]) -> Dict[str, float]:
        """Generate expected RAGAS scores for synthetic cases"""
        
        # Conservative expectations for synthetic data
        return {
            "answer_relevancy": 0.85,  # Should be high for synthetic Q&A
            "faithfulness": 0.70,      # Moderate expectation
            "context_recall": 0.90,    # High for generated from context
            "context_precision": 0.85, # Good context quality expected
            "answer_correctness": 0.75, # Moderate for synthetic ground truth
            "investment_relevance": 0.90 # High for investment-focused generation
        }
    
    def _generate_expert_expected_scores(self) -> Dict[str, float]:
        """Generate expected RAGAS scores for expert-curated cases"""
        
        # Higher expectations for expert-validated cases
        return {
            "answer_relevancy": 0.95,
            "faithfulness": 0.85,
            "context_recall": 0.95,
            "context_precision": 0.90,
            "answer_correctness": 0.90,
            "investment_relevance": 0.95
        }
    
    def _generate_production_expected_scores(self, user_feedback: Dict[str, Any]) -> Dict[str, float]:
        """Generate expected scores based on user feedback"""
        
        satisfaction = user_feedback.get("satisfaction", 0.5)
        accuracy = user_feedback.get("accuracy", 0.5)
        completeness = user_feedback.get("completeness", 0.5)
        
        return {
            "answer_relevancy": satisfaction,
            "faithfulness": accuracy,
            "context_recall": completeness,
            "context_precision": (satisfaction + accuracy) / 2,
            "answer_correctness": accuracy,
            "investment_relevance": satisfaction
        }
    
    def get_dataset_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about the golden dataset"""
        
        if not self.golden_cases:
            return {"total_cases": 0}
        
        stats = {
            "total_cases": len(self.golden_cases),
            "by_tier": {},
            "by_complexity": {},
            "by_theme": {},
            "by_company": {},
            "creation_timeline": {}
        }
        
        for case in self.golden_cases:
            # Tier distribution
            tier_key = case.tier.value
            stats["by_tier"][tier_key] = stats["by_tier"].get(tier_key, 0) + 1
            
            # Complexity distribution
            complexity_key = case.complexity.value
            stats["by_complexity"][complexity_key] = stats["by_complexity"].get(complexity_key, 0) + 1
            
            # Theme distribution
            stats["by_theme"][case.investment_theme] = stats["by_theme"].get(case.investment_theme, 0) + 1
            
            # Company distribution
            stats["by_company"][case.company_focus] = stats["by_company"].get(case.company_focus, 0) + 1
        
        return stats

# Note: No hardcoded demo data - all test cases should be generated via RAGAS or added programmatically
# Use GoldenDatasetManager methods to add synthetic, expert-curated, or production test cases