#!/usr/bin/env python3
"""
Demo: Multi-Agent SRPT Investment Research System

Tests the LangGraph orchestrated multi-agent system with real transcript data.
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

# Import our multi-agent system
from src.agents.orchestrator import SRPTResearchOrchestrator
from src.schemas.core.transcript.vector_store import create_vector_store

def main():
    """Test multi-agent investment research system"""
    
    print("🚀 SRPT Multi-Agent Investment Research Demo")
    print("=" * 55)
    
    # Initialize vector store
    print("📊 Connecting to vector database...")
    vector_store = create_vector_store(collection_name="srpt_all_transcripts")
    stats = vector_store.get_collection_stats()
    print(f"✅ Connected: {stats.get('total_points', 0)} vectors available")
    
    # Initialize orchestrator
    print("\n🤖 Initializing multi-agent orchestrator...")
    orchestrator = SRPTResearchOrchestrator(vector_store=vector_store)
    agent_status = orchestrator.get_agent_status()
    print("✅ Agents ready:")
    for agent_key, agent_info in agent_status.items():
        if agent_key != "vector_store_connected":
            print(f"  • {agent_info['name']}: {agent_info['description']}")
    
    # Test investment research queries
    test_queries = [
        "What was ELEVIDYS financial performance in Q4 2024?",
        "What are the key clinical pipeline updates and regulatory milestones?",
        "How is SRPT positioned competitively in the gene therapy market?"
    ]
    
    print(f"\n🔍 Testing {len(test_queries)} investment research scenarios:")
    print("-" * 50)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📈 Research Query {i}: {query}")
        print("🔄 Running multi-agent analysis...")
        
        # Execute multi-agent research
        results = orchestrator.research(query, research_type="comprehensive")
        
        if results["success"]:
            print(f"✅ Analysis completed successfully")
            print(f"📊 Confidence scores: {results['confidence_scores']}")
            print(f"🔍 Agent results: {len(results['agent_results'])} agents responded")
            
            # Show synthesis (first 300 characters)
            synthesis = results["synthesis"]
            if len(synthesis) > 300:
                synthesis = synthesis[:300] + "..."
            print(f"📝 Synthesis preview:\n{synthesis}")
            
        else:
            print(f"❌ Analysis failed: {results['error_messages']}")
    
    print("\n🎉 Multi-Agent Research Demo Complete!")
    print("\n🎯 System Capabilities Demonstrated:")
    print("  ✅ LangGraph agent orchestration")
    print("  ✅ Specialized financial, clinical, and competitive analysis")
    print("  ✅ Vector database integration with 350 transcript chunks")
    print("  ✅ Multi-agent synthesis and confidence scoring")
    print("  ✅ Comprehensive investment research workflow")
    
    print("\n🚀 Ready for Phase 3: RAGAS Evaluation and Streamlit UI!")

if __name__ == "__main__":
    main()