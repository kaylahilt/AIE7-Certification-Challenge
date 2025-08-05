#!/usr/bin/env python3
"""
Demo: Enhanced Financial Agent with Polygon API Integration
Shows real-time market data integration with transcript analysis
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agents.financial_agent import FinancialAgent
from src.schemas.core.transcript.vector_store import create_vector_store

def demo_enhanced_financial_analysis():
    """Demonstrate enhanced financial analysis with market data"""
    
    print("🚀 Enhanced Financial Agent Demo")
    print("=" * 50)
    
    # Initialize components
    vector_store = create_vector_store(collection_name="srpt_all_transcripts")
    polygon_api_key = os.getenv("POLYGON_API_KEY")
    
    if not polygon_api_key:
        print("⚠️  Warning: POLYGON_API_KEY not found. Market data tools disabled.")
        print("   Add POLYGON_API_KEY to .env file for full functionality.")
    
    # Create enhanced financial agent
    financial_agent = FinancialAgent(
        vector_store=vector_store,
        polygon_api_key=polygon_api_key
    )
    
    print(f"\n✅ Financial Agent initialized")
    print(f"   • Market tools available: {len(financial_agent.market_tools)}")
    print(f"   • Polygon integration: {'✅ Active' if financial_agent.polygon else '❌ Disabled'}")
    
    # Demo queries
    test_queries = [
        {
            "query": "What was ELEVIDYS revenue growth in the most recent quarter?",
            "ticker": "SRPT",
            "description": "Transcript analysis + real-time market context"
        },
        {
            "query": "How does the company's cash flow position look for supporting operations?",
            "ticker": "SRPT", 
            "description": "Financial analysis with current market data"
        }
    ]
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n🧪 Test Query {i}: {test['description']}")
        print(f"   Query: {test['query']}")
        print(f"   Ticker: {test['ticker']}")
        
        # Run enhanced analysis
        try:
            results = financial_agent.enhanced_financial_analysis(
                query=test["query"],
                ticker=test["ticker"]
            )
            
            print(f"\n📊 Analysis Results:")
            print(f"   • Agent: {results.get('agent', 'Unknown')}")
            print(f"   • Analysis Type: {results.get('analysis_type', 'Unknown')}")
            print(f"   • Confidence: {results.get('confidence', 0):.3f}")
            print(f"   • Source Chunks: {results.get('source_chunks', 0)}")
            
            # Show transcript analysis
            analysis = results.get('analysis', 'No analysis available')
            print(f"\n📝 Transcript Analysis:")
            print(f"   {analysis[:200]}{'...' if len(analysis) > 200 else ''}")
            
            # Show market context if available
            if 'market_context' in results:
                print(f"\n💹 Real-Time Market Context:")
                market_data = results['market_context']
                for tool_name, data in market_data.items():
                    print(f"   • {tool_name}: {str(data)[:100]}{'...' if len(str(data)) > 100 else ''}")
            else:
                print(f"\n💹 Market Context: Not available (check POLYGON_API_KEY)")
            
            print(f"\n" + "="*50)
            
        except Exception as e:
            print(f"❌ Error running analysis: {str(e)}")
    
    # Show available tools
    if financial_agent.market_tools:
        print(f"\n🛠️  Available Market Data Tools:")
        for tool in financial_agent.market_tools:
            print(f"   • {tool.name}: {tool.description}")
    
    print(f"\n✅ Demo completed successfully!")

if __name__ == "__main__":
    demo_enhanced_financial_analysis()