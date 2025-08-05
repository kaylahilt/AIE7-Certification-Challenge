#!/usr/bin/env python3
"""
Debug Vector Database Content

Let's see exactly what's in our vector database and understand the low scores.
"""

import os
import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file from parent directory")
except ImportError:
    print("⚠️  python-dotenv not available")

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def debug_vector_content():
    """Debug what's actually in the vector database"""
    
    print("🔍 Vector Database Content Analysis")
    print("=" * 50)
    
    try:
        from src.schemas.core.transcript.vector_store import create_vector_store
        from qdrant_client import QdrantClient
        
        # Connect to vector store
        vector_store = create_vector_store(collection_name="test_integration")
        stats = vector_store.get_collection_stats()
        
        print(f"📊 Collection Stats:")
        print(f"  Name: {stats.get('collection_name', 'unknown')}")
        print(f"  Total Points: {stats.get('total_points', 0)}")
        print(f"  Dimensions: {stats.get('vector_size', 0)}")
        
        # Get raw points from Qdrant to see actual content
        client = QdrantClient(host="localhost", port=6333)
        
        # Scroll through all points
        points_result = client.scroll(
            collection_name="test_integration",
            limit=20,  # Get all points
            with_payload=True,  # Include metadata
            with_vectors=False  # Don't need vectors for this analysis
        )
        
        points = points_result[0]  # First element is the list of points
        
        print(f"\n📋 Found {len(points)} chunks in database:")
        print("=" * 50)
        
        for i, point in enumerate(points, 1):
            payload = point.payload
            
            print(f"\n🔍 CHUNK {i}:")
            print(f"  ID: {point.id}")
            print(f"  Document: {payload.get('document_id', 'unknown')}")
            print(f"  Quarter: {payload.get('quarter', 'unknown')}")
            print(f"  Section: {payload.get('section_type', 'unknown')}")
            print(f"  Speaker: {payload.get('speaker', 'unknown')}")
            print(f"  Length: {payload.get('text_length', 0)} chars")
            
            # Show topics
            topic_keys = [k for k in payload.keys() if k.startswith('topic_')]
            if topic_keys:
                print(f"  Topics:")
                categories = [payload.get(k) for k in payload.keys() if k.endswith('_category')]
                relevances = [payload.get(k) for k in payload.keys() if k.endswith('_relevance')]
                for cat, rel in zip(categories, relevances):
                    print(f"    - {cat} (relevance: {rel})")
            
            # Show first 200 chars of content
            content = point.payload.get('page_content', 'No content')
            print(f"  Content: {content[:200]}...")
            print("-" * 40)
        
        # Now test some searches with lower thresholds
        print(f"\n🎯 Testing Search with Lower Thresholds:")
        print("=" * 50)
        
        test_queries = [
            "revenue guidance performance",
            "Elevidys commercial launch", 
            "financial results"
        ]
        
        for query in test_queries:
            print(f"\n💡 Query: '{query}'")
            
            # Test with very low threshold
            results = vector_store.semantic_search(
                query=query, 
                k=3, 
                score_threshold=0.0  # No threshold - see all results
            )
            
            print(f"  Found {len(results)} results:")
            for j, result in enumerate(results[:3], 1):
                score = result['similarity_score']
                speaker = result['speaker']
                section = result['section_type']
                length = len(result['content'])
                content_preview = result['content'][:100].replace('\n', ' ')
                
                print(f"    {j}. Score: {score:.4f} | {speaker} ({section}) | {length} chars")
                print(f"       Content: {content_preview}...")
        
        print(f"\n📈 Analysis of Low Scores:")
        print("=" * 30)
        print("• Cosine similarity scores range from -1 to 1")
        print("• Scores > 0.7 = very similar")
        print("• Scores 0.4-0.7 = moderately similar") 
        print("• Scores 0.2-0.4 = somewhat similar")
        print("• Scores < 0.2 = not very similar")
        print("\n💡 Low scores may indicate:")
        print("• Queries don't match chunk content well")
        print("• Chunks are too short/procedural")
        print("• Need more substantive content chunks")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_vector_content()