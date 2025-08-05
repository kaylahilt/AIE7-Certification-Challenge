#!/usr/bin/env python3
"""
Show Executive Summary Content

Let's see what's actually in the highest-scoring chunk (the executive summary).
"""

import os
import sys
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def show_executive_summary():
    """Show the full executive summary content"""
    
    print("📊 Executive Summary Analysis - Q2 2024 SRPT")
    print("=" * 60)
    
    try:
        from qdrant_client import QdrantClient
        
        # Connect directly to Qdrant
        client = QdrantClient(host="localhost", port=6333)
        
        # Get all points
        points_result = client.scroll(
            collection_name="test_integration",
            limit=20,
            with_payload=True,
            with_vectors=False
        )
        
        points = points_result[0]
        
        # Find the executive summary (longest content)
        exec_summary_point = None
        max_length = 0
        
        for point in points:
            content = point.payload.get('page_content', '')
            if len(content) > max_length:
                max_length = len(content)
                exec_summary_point = point
        
        if exec_summary_point:
            content = exec_summary_point.payload.get('page_content', '')
            
            print(f"📄 Executive Summary Content ({len(content)} characters):")
            print("=" * 60)
            print(content)
            print("=" * 60)
            
            # Analyze what financial information is actually in here
            print(f"\n💰 Financial Keywords Found:")
            financial_keywords = [
                'revenue', 'guidance', 'cash', 'profit', 'margin', 'earnings',
                'million', 'billion', 'growth', 'performance', 'results',
                'elevidys', 'commercial', 'launch', 'sales'
            ]
            
            content_lower = content.lower()
            found_keywords = []
            for keyword in financial_keywords:
                if keyword in content_lower:
                    count = content_lower.count(keyword)
                    found_keywords.append(f"{keyword} ({count}x)")
            
            print(f"  Found: {', '.join(found_keywords)}")
            
            # Show key financial sentences
            print(f"\n📈 Key Financial Sentences:")
            sentences = content.split('.')
            financial_sentences = []
            for sentence in sentences:
                sentence = sentence.strip()
                if any(kw in sentence.lower() for kw in ['revenue', 'million', 'guidance', 'elevidys', 'cash', 'profit']):
                    if len(sentence) > 20:  # Skip very short fragments
                        financial_sentences.append(sentence)
            
            for i, sentence in enumerate(financial_sentences[:5], 1):
                print(f"  {i}. {sentence}.")
        
        else:
            print("❌ No executive summary found")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    show_executive_summary()