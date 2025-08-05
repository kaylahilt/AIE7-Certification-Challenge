#!/usr/bin/env python3
"""
Demo: LangSmith Monitoring Integration
Demonstrates comprehensive monitoring of biotech investment research workflows
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agents.orchestrator import BiotechResearchOrchestrator
from src.schemas.core.transcript.vector_store import create_vector_store
from src.monitoring.langsmith_setup import biotech_monitor, log_evaluation
from src.evaluation.ragas_evaluator import SRPTInvestmentEvaluator

def demo_langsmith_integration():
    """Demonstrate LangSmith monitoring integration"""
    
    print("🔍 LangSmith Monitoring Demo")
    print("=" * 50)
    
    # Check LangSmith configuration
    print(f"📊 LangSmith Status:")
    print(f"   • API Key: {'✅ Configured' if biotech_monitor.api_key else '❌ Missing'}")
    print(f"   • Project: {biotech_monitor.project_name}")
    print(f"   • Monitoring: {'✅ Enabled' if biotech_monitor.enabled else '❌ Disabled'}")
    
    if not biotech_monitor.enabled:
        print("\n⚠️  LangSmith monitoring is disabled. Check your LANGSMITH_API_KEY in .env")
        return
    
    # Initialize system components
    print(f"\n🚀 Initializing Research System...")
    vector_store = create_vector_store(collection_name="srpt_all_transcripts")
    orchestrator = BiotechResearchOrchestrator(vector_store=vector_store)
    evaluator = SRPTInvestmentEvaluator(orchestrator=orchestrator)
    
    # Test queries for monitoring
    test_queries = [
        {
            "query": "What are the key revenue drivers for ELEVIDYS and their growth trajectory?",
            "research_type": "financial",
            "description": "Financial analysis with monitoring"
        },
        {
            "query": "What clinical milestones are coming up and how might they impact valuation?",
            "research_type": "clinical", 
            "description": "Clinical analysis with monitoring"
        },
        {
            "query": "How does the competitive landscape look for neuromuscular disease treatments?",
            "research_type": "comprehensive",
            "description": "Comprehensive multi-agent analysis"
        }
    ]
    
    print(f"\n🧪 Testing Monitored Workflows...")
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n{'='*20} Test {i} {'='*20}")
        print(f"🎯 Query: {test['query']}")
        print(f"📋 Type: {test['research_type']}")
        print(f"📝 Description: {test['description']}")
        
        try:
            # Run monitored research workflow
            print(f"\n🔄 Executing monitored workflow...")
            results = orchestrator.research(
                query=test["query"],
                research_type=test["research_type"]
            )
            
            print(f"✅ Workflow completed successfully")
            print(f"   • Agents used: {list(results.get('agent_results', {}).keys())}")
            print(f"   • Synthesis length: {len(results.get('synthesis', ''))}")
            print(f"   • Confidence scores: {results.get('confidence_scores', {})}")
            
            # Log to monitoring (this is automatic but we can check)
            if biotech_monitor.enabled:
                print(f"📊 Logged to LangSmith project: {biotech_monitor.project_name}")
            
        except Exception as e:
            print(f"❌ Error in workflow: {str(e)}")
    
    # Demonstrate evaluation monitoring
    print(f"\n{'='*50}")
    print(f"🧪 Testing Evaluation Monitoring...")
    
    try:
        # Generate synthetic evaluation data
        print(f"📚 Generating evaluation data...")
        sample_results = vector_store.investment_search("ELEVIDYS revenue performance", investment_focus="financial")
        
        if sample_results:
            from src.evaluation.synthetic_data_generator import InvestmentQAGenerator
            qa_generator = InvestmentQAGenerator()
            qa_dataset = qa_generator.generate_questions_from_chunk(sample_results[0], num_questions=1)
            
            if qa_dataset:
                print(f"✅ Generated {len(qa_dataset)} evaluation samples")
                
                # Run evaluation with monitoring
                print(f"🔍 Running RAGAS evaluation with monitoring...")
                evaluation_results = evaluator.evaluate_system(qa_dataset, sample_size=1)
                
                # Log evaluation results
                log_evaluation(
                    evaluation_results=evaluation_results,
                    query=qa_dataset[0]["question"],
                    agent_name="orchestrator"
                )
                
                print(f"✅ Evaluation completed and logged to LangSmith")
                print(f"   • RAGAS metrics: {len(evaluation_results.get('ragas_metrics', {}))}")
                print(f"   • Investment metrics: {evaluation_results.get('investment_metrics', {}).get('investment_relevance_avg', 0):.3f}")
            
        else:
            print(f"⚠️  No sample data available for evaluation")
            
    except Exception as e:
        print(f"❌ Error in evaluation monitoring: {str(e)}")
    
    # Show LangSmith dashboard information
    print(f"\n{'='*50}")
    print(f"📊 LangSmith Dashboard Information:")
    print(f"   • Project: {biotech_monitor.project_name}")
    print(f"   • URL: https://smith.langchain.com/")
    print(f"   • All workflows, agent calls, and evaluations are now tracked")
    print(f"   • Use filters: 'biotech-research', 'agent', 'evaluation'")
    print(f"   • Monitor performance, costs, and quality metrics")
    
    print(f"\n✅ LangSmith monitoring demo completed!")

if __name__ == "__main__":
    demo_langsmith_integration()