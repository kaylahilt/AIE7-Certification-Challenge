"""
RAGAS Evaluation System for SRPT Investment Research

Evaluates multi-agent system performance using RAGAS metrics and custom investment metrics.
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from datasets import Dataset

# RAGAS imports
from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    faithfulness,
    context_recall,
    context_precision,
    answer_correctness
)

class BiotechInvestmentEvaluator:
    """
    RAGAS-based evaluator for biotech investment research system
    """
    
    def __init__(self, orchestrator=None):
        """
        Initialize evaluator
        
        Args:
            orchestrator: Multi-agent orchestrator to evaluate
        """
        self.orchestrator = orchestrator
        
        # RAGAS metrics
        self.ragas_metrics = [
            answer_relevancy,
            faithfulness, 
            context_recall,
            context_precision,
            answer_correctness
        ]
        
        print("✅ RAGAS evaluator initialized with metrics:")
        for metric in self.ragas_metrics:
            print(f"  • {metric.name}")
    
    def evaluate_system(self, qa_dataset: List[Dict[str, Any]], sample_size: int = 20) -> Dict[str, Any]:
        """
        Evaluate multi-agent system using RAGAS metrics
        
        Args:
            qa_dataset: List of Q&A pairs with expected answers
            sample_size: Number of samples to evaluate
            
        Returns:
            Evaluation results
        """
        print(f"🧪 Evaluating system with {sample_size} samples...")
        
        # Sample dataset for evaluation
        eval_samples = qa_dataset[:sample_size]
        
        # Generate system responses
        system_responses = []
        for i, sample in enumerate(eval_samples):
            print(f"🤖 Generating response {i+1}/{sample_size}")
            
            question = sample['question']
            expected_answer = sample['expected_answer']
            context = sample.get('context', '')
            
            # Get system response
            if self.orchestrator:
                result = self.orchestrator.research(question, research_type="comprehensive")
                system_answer = result.get('synthesis', 'No answer generated')
                contexts = [context]  # Original transcript context
            else:
                system_answer = "System not available"
                contexts = [context]
            
            system_responses.append({
                "question": question,
                "answer": system_answer,
                "contexts": [context] if isinstance(context, str) else contexts,  # Ensure list format
                "ground_truth": expected_answer,
                "investment_theme": sample.get('investment_theme', 'unknown'),
                "quarter": sample.get('quarter', 'Unknown')
            })
        
        # Convert to RAGAS dataset format
        ragas_dataset = Dataset.from_pandas(pd.DataFrame(system_responses))
        
        # Run RAGAS evaluation
        try:
            print("🔍 Running RAGAS evaluation...")
            evaluation_result = evaluate(
                dataset=ragas_dataset,
                metrics=self.ragas_metrics
            )
            
            # Calculate custom investment metrics
            investment_metrics = self._calculate_investment_metrics(system_responses)
            
            # Combine results
            # Extract RAGAS metrics using the correct method
            ragas_metrics = {}
            try:
                # RAGAS results are accessed through string representation parsing
                result_str = str(evaluation_result)
                print(f"🔍 RAGAS raw result: {result_str}")
                
                # Parse the string representation to extract metrics
                import ast
                try:
                    # The string representation is a dict-like format
                    result_dict = ast.literal_eval(result_str)
                    ragas_metrics = result_dict
                    print(f"✅ Extracted RAGAS metrics: {ragas_metrics}")
                except:
                    # Fallback: manual parsing
                    print("🔄 Using fallback parsing method...")
                    for metric in self.ragas_metrics:
                        metric_name = metric.name
                        # Look for the metric in the string
                        if f"'{metric_name}'" in result_str:
                            # Extract the value using string parsing
                            import re
                            pattern = f"'{metric_name}':\s*([0-9.]+)"
                            match = re.search(pattern, result_str)
                            if match:
                                ragas_metrics[metric_name] = float(match.group(1))
                    
            except Exception as e:
                print(f"⚠️  Error extracting RAGAS metrics: {e}")
                # Final fallback: use individual scores if available
                if hasattr(evaluation_result, 'scores') and evaluation_result.scores:
                    print("🔄 Using individual scores as fallback...")
                    # Calculate averages from individual scores
                    individual_scores = evaluation_result.scores
                    for metric in self.ragas_metrics:
                        metric_name = metric.name
                        scores = [score.get(metric_name, 0) for score in individual_scores if metric_name in score]
                        if scores:
                            ragas_metrics[metric_name] = sum(scores) / len(scores)
                        else:
                            ragas_metrics[metric_name] = 0.0
            
            final_results = {
                "timestamp": datetime.now().isoformat(),
                "sample_size": sample_size,
                "ragas_metrics": ragas_metrics,
                "investment_metrics": investment_metrics,
                "detailed_responses": system_responses
            }
            
            self._print_evaluation_summary(final_results)
            
            return final_results
            
        except Exception as e:
            print(f"❌ RAGAS evaluation failed: {str(e)}")
            print(f"❌ Exception type: {type(e)}")
            import traceback
            print(f"❌ Full traceback:")
            traceback.print_exc()
            return {
                "timestamp": datetime.now().isoformat(),
                "sample_size": sample_size,
                "error": f"{type(e).__name__}: {str(e)}",
                "investment_metrics": self._calculate_investment_metrics(system_responses),
                "detailed_responses": system_responses
            }
    
    def _calculate_investment_metrics(self, responses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate custom investment-specific metrics"""
        
        investment_scores = []
        theme_performance = {}
        quarter_performance = {}
        
        for response in responses:
            # Calculate investment relevance score
            answer = response['answer'].lower()
            question = response['question'].lower()
            theme = response.get('investment_theme', 'unknown')
            quarter = response.get('quarter', 'Unknown')
            
            # Use lightweight LLM for investment relevance scoring
            investment_score = self._llm_investment_relevance_score(
                response['question'], response['answer']
            )
            investment_scores.append(investment_score)
            
            # Track performance by theme
            if theme not in theme_performance:
                theme_performance[theme] = []
            theme_performance[theme].append(investment_score)
            
            # Track performance by quarter
            if quarter not in quarter_performance:
                quarter_performance[quarter] = []
            quarter_performance[quarter].append(investment_score)
        
        # Calculate averages
        avg_theme_performance = {
            theme: sum(scores) / len(scores) 
            for theme, scores in theme_performance.items()
        }
        
        avg_quarter_performance = {
            quarter: sum(scores) / len(scores)
            for quarter, scores in quarter_performance.items()
        }
        
        return {
            "investment_relevance_avg": sum(investment_scores) / len(investment_scores) if investment_scores else 0,
            "investment_relevance_scores": investment_scores,
            "theme_performance": avg_theme_performance,
            "quarter_performance": avg_quarter_performance,
            "total_evaluated": len(responses)
        }
    
    def _llm_investment_relevance_score(self, question: str, answer: str) -> float:
        """Use lightweight LLM to score investment relevance (0-1)"""
        
        try:
            # Use GPT-4o-mini for cost-effective scoring
            from openai import OpenAI
            
            client = OpenAI()
            
            scoring_prompt = f"""
            You are an expert investment research evaluator. Score how relevant this answer is for biotech investment decision-making.
            
            Question: {question}
            
            Answer: {answer}
            
            Scoring criteria:
            - 0.9-1.0: Highly relevant with specific financial/clinical/competitive insights for investment decisions
            - 0.7-0.8: Good investment relevance with actionable information  
            - 0.5-0.6: Moderate relevance, some investment context but lacks depth
            - 0.3-0.4: Limited investment relevance, mostly general information
            - 0.0-0.2: Poor investment relevance, lacks actionable insights
            
            Return ONLY a single number between 0.0 and 1.0 (e.g., 0.85)
            """
            
            response = client.chat.completions.create(
                model="gpt-4.1-mini",  # Consistent model choice
                messages=[{"role": "user", "content": scoring_prompt}],
                max_tokens=10,
                temperature=0.1  # Low temperature for consistent scoring
            )
            
            score_text = response.choices[0].message.content.strip()
            
            # Extract numeric score
            try:
                score = float(score_text)
                return max(0.0, min(1.0, score))  # Clamp to 0-1 range
            except ValueError:
                print(f"⚠️ Could not parse LLM score: {score_text}")
                return 0.5  # Default to medium score
                
        except Exception as e:
            print(f"⚠️ LLM scoring error: {str(e)}")
            # Fallback to weighted keyword-based scoring
            return self._fallback_keyword_scoring(answer)
    
    def _fallback_keyword_scoring(self, answer: str) -> float:
        """Fallback keyword-based scoring if LLM fails"""
        
        answer_lower = answer.lower()
        
        # Investment-relevant keywords with weights
        keyword_weights = {
            # Financial keywords (high weight)
            'revenue': 0.15, 'growth': 0.15, 'margin': 0.12, 'guidance': 0.12,
            'cash flow': 0.15, 'profitability': 0.12, 'earnings': 0.10,
            
            # Clinical keywords (medium-high weight)  
            'clinical': 0.10, 'trial': 0.10, 'efficacy': 0.08, 'safety': 0.08,
            'fda': 0.12, 'approval': 0.12, 'regulatory': 0.08,
            
            # Competitive keywords (medium weight)
            'competitive': 0.08, 'market': 0.08, 'competitor': 0.08,
            'positioning': 0.06, 'advantage': 0.06,
            
            # Investment decision keywords (high weight)
            'investment': 0.15, 'valuation': 0.12, 'risk': 0.10,
            'opportunity': 0.08, 'outlook': 0.08
        }
        
        total_score = 0.0
        for keyword, weight in keyword_weights.items():
            if keyword in answer_lower:
                total_score += weight
        
        return min(total_score, 1.0)  # Cap at 1.0
    
    def _print_evaluation_summary(self, results: Dict[str, Any]):
        """Print formatted evaluation summary"""
        print("\n🎯 RAGAS Evaluation Results")
        print("=" * 40)
        
        # RAGAS metrics
        if "ragas_metrics" in results:
            print("📊 RAGAS Metrics:")
            for metric_name, score in results["ragas_metrics"].items():
                if isinstance(score, (int, float)):
                    print(f"  • {metric_name}: {score:.3f}")
        
        # Investment metrics
        inv_metrics = results.get("investment_metrics", {})
        print(f"\n💰 Investment Metrics:")
        print(f"  • Investment Relevance: {inv_metrics.get('investment_relevance_avg', 0):.3f}")
        print(f"  • Total Evaluated: {inv_metrics.get('total_evaluated', 0)}")
        
        # Theme performance
        theme_perf = inv_metrics.get("theme_performance", {})
        if theme_perf:
            print(f"\n🎯 Performance by Investment Theme:")
            for theme, score in theme_perf.items():
                print(f"  • {theme}: {score:.3f}")
        
        # Quarter performance
        quarter_perf = inv_metrics.get("quarter_performance", {})
        if quarter_perf:
            print(f"\n📅 Performance by Quarter:")
            for quarter, score in quarter_perf.items():
                print(f"  • {quarter}: {score:.3f}")
    
    def save_evaluation_results(self, results: Dict[str, Any], filename: str) -> str:
        """Save evaluation results to JSON file"""
        filepath = f"data/evaluation/{filename}"
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"💾 Saved evaluation results to {filepath}")
        return filepath
    
    def benchmark_system(self, qa_dataset: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run comprehensive benchmarking of the investment research system
        
        Args:
            qa_dataset: Full Q&A dataset
            
        Returns:
            Comprehensive benchmark results
        """
        print("🏆 Running Comprehensive System Benchmark")
        print("=" * 50)
        
        # Run evaluations with different sample sizes
        benchmark_results = {
            "timestamp": datetime.now().isoformat(),
            "dataset_size": len(qa_dataset),
            "evaluations": {}
        }
        
        sample_sizes = [10, 20, 50] if len(qa_dataset) >= 50 else [min(10, len(qa_dataset))]
        
        for sample_size in sample_sizes:
            if sample_size <= len(qa_dataset):
                print(f"\n📊 Evaluating with {sample_size} samples...")
                eval_results = self.evaluate_system(qa_dataset, sample_size)
                benchmark_results["evaluations"][f"sample_{sample_size}"] = eval_results
        
        # Save benchmark results
        benchmark_file = f"srpt_benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.save_evaluation_results(benchmark_results, benchmark_file)
        
        return benchmark_results