"""
LangSmith Monitoring Setup for Biotech Investment Research System

Provides comprehensive tracking, logging, and performance monitoring
for all LLM interactions and agent workflows.
"""

import os
import logging
from typing import Dict, Any, Optional
from contextlib import contextmanager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class BiotechLangSmithMonitor:
    """Enhanced LangSmith monitoring for biotech investment research"""
    
    def __init__(self):
        self.api_key = os.getenv("LANGSMITH_API_KEY")
        self.project_name = os.getenv("LANGSMITH_PROJECT", "biotech-investment-research")
        self.enabled = True
        
        self._configure_langsmith()
        logging.info(f"✅ LangSmith monitoring initialized for project: {self.project_name}")
    
    def _configure_langsmith(self):
        """Configure LangSmith environment"""
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = self.api_key
        os.environ["LANGCHAIN_PROJECT"] = self.project_name
        
        logging.info(f"✅ LangSmith monitoring enabled for project: {self.project_name}")
    
    @contextmanager
    def trace_agent_workflow(self, agent_name: str, query: str, metadata: Dict[str, Any] = None):
        """Context manager for tracing agent workflows"""
        try:
            # Import here to avoid dependency issues when LangSmith is disabled
            from langsmith import Client
            from langchain.callbacks import tracing_v2_enabled
            
            client = Client()
            
            trace_metadata = {
                "agent_name": agent_name,
                "query_type": self._classify_query(query),
                "query_length": len(query),
                **(metadata or {})
            }
            
            with tracing_v2_enabled(
                project_name=self.project_name,
                tags=[agent_name, "biotech-research"]
            ) as cb:
                yield cb
                
        except ImportError:
            logging.warning("LangSmith not installed. Install with: pip install langsmith")
            yield None
        except Exception as e:
            logging.error(f"LangSmith tracing error: {str(e)}")
            yield None
    
    def log_evaluation_metrics(self, 
                              evaluation_results: Dict[str, Any], 
                              query: str,
                              agent_name: str = "unknown"):
        """Log RAGAS evaluation metrics to LangSmith"""
        try:
            from langsmith import Client
            
            client = Client()
            
            # Create evaluation dataset entry
            dataset_name = f"{self.project_name}-evaluations"
            
            # Log the evaluation
            client.create_run(
                name=f"evaluation-{agent_name}",
                run_type="evaluation",
                inputs={"query": query},
                outputs=evaluation_results,
                project_name=self.project_name,
                tags=["evaluation", "ragas", agent_name],
                extra={
                    "evaluation_metrics": evaluation_results.get("ragas_metrics", {}),
                    "investment_metrics": evaluation_results.get("investment_metrics", {}),
                    "sample_size": evaluation_results.get("sample_size", 1)
                }
            )
            
            logging.info(f"📊 Logged evaluation metrics for {agent_name}")
            
        except Exception as e:
            logging.error(f"Failed to log evaluation metrics: {str(e)}")
    
    def log_multi_agent_workflow(self, 
                                orchestrator_results: Dict[str, Any],
                                query: str):
        """Log complete multi-agent workflow results"""
        try:
            from langsmith import Client
            
            client = Client()
            
            # Extract agent results
            agent_results = orchestrator_results.get("agent_results", {})
            
            # Log orchestrator run
            client.create_run(
                name="multi-agent-orchestration",
                run_type="chain",
                inputs={"query": query, "research_type": orchestrator_results.get("research_type", "comprehensive")},
                outputs=orchestrator_results,
                project_name=self.project_name,
                tags=["orchestrator", "multi-agent", "biotech-research"],
                extra={
                    "agents_used": list(agent_results.keys()),
                    "synthesis_quality": orchestrator_results.get("synthesis", "")[:100],
                    "confidence_scores": orchestrator_results.get("confidence_scores", {})
                }
            )
            
            # Log individual agent runs
            for agent_name, agent_result in agent_results.items():
                client.create_run(
                    name=f"agent-{agent_name}",
                    run_type="llm",
                    inputs={"query": query},
                    outputs=agent_result,
                    project_name=self.project_name,
                    tags=["agent", agent_name, "biotech-research"],
                    extra={
                        "agent_confidence": agent_result.get("confidence", 0),
                        "source_chunks": agent_result.get("source_chunks", 0),
                        "key_metrics_count": len(agent_result.get("key_metrics", []))
                    }
                )
            
            logging.info(f"🔄 Logged multi-agent workflow with {len(agent_results)} agents")
            
        except Exception as e:
            logging.error(f"Failed to log multi-agent workflow: {str(e)}")
    
    def _classify_query(self, query: str) -> str:
        """Classify query type for better organization"""
        query_lower = query.lower()
        
        if any(term in query_lower for term in ["revenue", "sales", "financial", "earnings", "cash"]):
            return "financial"
        elif any(term in query_lower for term in ["clinical", "trial", "fda", "regulatory", "approval"]):
            return "clinical"
        elif any(term in query_lower for term in ["competitor", "competitive", "market share", "comparison"]):
            return "competitive"
        elif any(term in query_lower for term in ["partnership", "collaboration", "deal", "acquisition"]):
            return "strategic"
        else:
            return "general"
    
    def create_evaluation_dataset(self, qa_pairs: list, dataset_name: str = None):
        """Create evaluation dataset in LangSmith"""
        try:
            from langsmith import Client
            
            client = Client()
            dataset_name = dataset_name or f"{self.project_name}-evaluation-dataset"
            
            # Create dataset
            dataset = client.create_dataset(
                dataset_name=dataset_name,
                description="Biotech investment research evaluation dataset"
            )
            
            # Add examples to dataset
            for qa_pair in qa_pairs:
                client.create_example(
                    dataset_id=dataset.id,
                    inputs={"question": qa_pair["question"]},
                    outputs={"expected_answer": qa_pair["expected_answer"]},
                    metadata={
                        "investment_theme": qa_pair.get("investment_theme", "unknown"),
                        "quarter": qa_pair.get("quarter", "unknown"),
                        "source_chunk_id": qa_pair.get("source_chunk_id", "unknown")
                    }
                )
            
            logging.info(f"📚 Created evaluation dataset '{dataset_name}' with {len(qa_pairs)} examples")
            return dataset
            
        except Exception as e:
            logging.error(f"Failed to create evaluation dataset: {str(e)}")
            return None

# Global monitor instance
biotech_monitor = BiotechLangSmithMonitor()

# Convenience functions
def trace_agent(agent_name: str, query: str, metadata: Dict[str, Any] = None):
    """Decorator/context manager for agent tracing"""
    return biotech_monitor.trace_agent_workflow(agent_name, query, metadata)

def log_evaluation(evaluation_results: Dict[str, Any], query: str, agent_name: str = "unknown"):
    """Log evaluation results"""
    biotech_monitor.log_evaluation_metrics(evaluation_results, query, agent_name)

def log_workflow(orchestrator_results: Dict[str, Any], query: str):
    """Log multi-agent workflow"""
    biotech_monitor.log_multi_agent_workflow(orchestrator_results, query)