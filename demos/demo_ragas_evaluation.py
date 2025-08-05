#!/usr/bin/env python3
"""
Demo: RAGAS Evaluation System for SRPT Investment Research

Tests the evaluation system with synthetic data generation and multi-agent assessment.
"""

import os
import sys
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file")
except ImportError:
    print("⚠️  python-dotenv not available")

# Import our evaluation system
from src.evaluation.synthetic_data_generator import InvestmentQAGenerator
from src.evaluation.ragas_evaluator import BiotechInvestmentEvaluator
from src.agents.orchestrator import BiotechResearchOrchestrator
from src.schemas.core.transcript.vector_store import create_vector_store

def main():
    """Test RAGAS evaluation system with synthetic data"""
    
    print("🧪 SRPT RAGAS Evaluation System Demo")
    print("=" * 45)
    
    # Initialize vector store
    print("📊 Connecting to vector database...")
    vector_store = create_vector_store(collection_name="srpt_all_transcripts")
    stats = vector_store.get_collection_stats()
    print(f"✅ Connected: {stats.get('total_points', 0)} vectors available")
    
    # Initialize orchestrator
    print("🤖 Initializing multi-agent orchestrator...")
    orchestrator = BiotechResearchOrchestrator(vector_store=vector_store)
    
    # Step 1: Generate synthetic Q&A dataset
    print("\n📝 Step 1: Generating Synthetic Q&A Dataset")
    print("-" * 40)
    
    qa_generator = InvestmentQAGenerator()
    
    # Get some high-quality transcript chunks for Q&A generation
    print("🔍 Searching for high-quality transcript chunks...")
    sample_queries = [
        "ELEVIDYS revenue performance",
        "clinical pipeline development", 
        "cash flow profitability",
        "FDA regulatory milestones",
        "competitive positioning"
    ]
    
    # Collect diverse chunks across investment themes
    all_chunks = []
    for query in sample_queries:
        results = vector_store.investment_search(query, investment_focus="financial")
        all_chunks.extend(results[:3])  # Top 3 per query
    
    print(f"✅ Collected {len(all_chunks)} diverse transcript chunks")
    
    # Generate synthetic Q&A dataset
    target_qa_size = 25  # Smaller for demo
    qa_dataset = qa_generator.generate_evaluation_dataset(all_chunks, target_qa_size)
    
    # Save dataset
    dataset_file = qa_generator.save_dataset(qa_dataset, "srpt_evaluation_dataset.json")
    
    # Step 2: Run RAGAS evaluation
    print(f"\n🎯 Step 2: RAGAS Evaluation")
    print("-" * 40)
    
    evaluator = BiotechInvestmentEvaluator(orchestrator=orchestrator)
    
    # Run evaluation with smaller sample for demo
    eval_sample_size = min(5, len(qa_dataset))  # Small sample for demo
    print(f"🧪 Running evaluation with {eval_sample_size} samples...")
    
    evaluation_results = evaluator.evaluate_system(qa_dataset, sample_size=eval_sample_size)
    
    # Step 3: Save and display results
    print(f"\n💾 Step 3: Results Summary")
    print("-" * 40)
    
    # Save results
    results_file = evaluator.save_evaluation_results(
        evaluation_results, 
        "srpt_ragas_demo_results.json"
    )
    
    # Display sample Q&A pairs
    print(f"\n📋 Sample Generated Q&A Pairs:")
    for i, qa in enumerate(qa_dataset[:3], 1):
        print(f"\n{i}. **Theme:** {qa.get('investment_theme', 'Unknown')}")
        print(f"   **Quarter:** {qa.get('quarter', 'Unknown')}")
        print(f"   **Question:** {qa['question']}")
        print(f"   **Expected Answer:** {qa['expected_answer'][:100]}...")
    
    print(f"\n🎉 RAGAS Evaluation Demo Complete!")
    print(f"\n📊 System Performance Summary:")
    
    inv_metrics = evaluation_results.get("investment_metrics", {})
    print(f"  ✅ Generated Dataset: {len(qa_dataset)} Q&A pairs")
    print(f"  ✅ Evaluation Sample: {eval_sample_size} samples")
    print(f"  ✅ Investment Relevance: {inv_metrics.get('investment_relevance_avg', 0):.3f}")
    print(f"  ✅ Coverage: {len(inv_metrics.get('theme_performance', {}))} investment themes")
    
    print(f"\n🚀 Phase 3 Complete: RAGAS Evaluation System Operational!")
    print(f"📁 Files generated:")
    print(f"  • Dataset: {dataset_file}")
    print(f"  • Results: {results_file}")

if __name__ == "__main__":
    main()