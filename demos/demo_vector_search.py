#!/usr/bin/env python3
"""
SRPT Vector Search Demo

Demonstrates semantic search capabilities on biotech transcript data.
"""

import os
import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    # Load from parent directory since we're in demos/
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file from parent directory")
except ImportError:
    print("⚠️  python-dotenv not available, using system environment variables")

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def demo_vector_search():
    """Demonstrate vector search with realistic investment queries"""
    
    print("🔍 SRPT Vector Search Demo")
    print("=" * 40)
    
    try:
        from src.schemas.core.transcript.vector_store import create_vector_store
        
        # Connect to existing vector store
        vector_store = create_vector_store(collection_name="test_integration")
        
        # Get stats
        stats = vector_store.get_collection_stats()
        print(f"📊 Database: {stats.get('total_points', 0)} vectors, {stats.get('vector_size', 0)}D")
        
        # Investment research queries
        queries = [
            ("revenue guidance performance", "💰"),
            ("Elevidys commercial launch", "🚀"), 
            ("clinical development progress", "🧬"),
            ("cash flow profitability", "📈"),
            ("regulatory approval FDA", "📋")
        ]
        
        print("\n🎯 Investment Research Queries:")
        print("-" * 40)
        
        for query, emoji in queries:
            print(f"\n{emoji} Query: '{query}'")
            
            # Use lower threshold for demo
            results = vector_store.semantic_search(
                query=query, 
                k=2, 
                score_threshold=0.3  # Lower threshold for demo
            )
            
            if results:
                for i, result in enumerate(results, 1):
                    score = result['similarity_score']
                    speaker = result['speaker']
                    section = result['section_type']
                    content = result['content'][:120]
                    
                    print(f"   {i}. Score: {score:.3f} | {speaker} ({section})")
                    
                    # Show topics if available
                    topics = result.get('topics', [])
                    if topics and topics[0].get('specific'):
                        topic_list = ', '.join(topics[0]['specific'][:2])
                        print(f"      🏷️  Topics: {topic_list}")
                    
                    print(f"      📝 Content: {content}...")
            else:
                print("   ⚠️  No matches found (try adding more transcripts)")
        
        # Show investment search example
        print(f"\n💡 Investment-Focused Search:")
        print("-" * 40)
        
        inv_results = vector_store.investment_search(
            "financial performance revenue", 
            investment_focus="financial"
        )
        
        if inv_results:
            best = inv_results[0]
            print(f"📊 Investment Score: {best.get('investment_relevance', 0):.3f}")
            print(f"🎤 Speaker: {best.get('speaker', 'Unknown')}")
            print(f"📝 Content: {best.get('content', '')[:150]}...")
        else:
            print("   💡 Add more transcripts for richer investment insights")
            
        print(f"\n✅ Vector search demo complete!")
        print("🚀 Ready to process more transcripts and build investment insights!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    demo_vector_search()