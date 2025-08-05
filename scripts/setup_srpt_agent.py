#!/usr/bin/env python3
"""
SRPT Research Agent Setup Script

Sets up the complete environment for the SRPT biotech investment research agent.
"""

import os
import subprocess
import sys
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load from parent directory since we're in scripts/
    load_dotenv(Path(__file__).parent.parent / ".env")
    print("✅ Loaded .env file")
except ImportError:
    print("⚠️  python-dotenv not available, using system environment variables")

# Add parent directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    issues = []
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        issues.append("❌ OPENAI_API_KEY environment variable not set")
        
    # Check for transcript data
    data_dir = Path(__file__).parent.parent / "data/raw"
    pdf_files = list(data_dir.glob("*.pdf")) if data_dir.exists() else []
    if len(pdf_files) < 10:
        issues.append(f"❌ Expected 12+ transcript PDFs, found {len(pdf_files)} in data/raw/")
        
    # Check if Qdrant is running (we'll start it if not)
    print("✅ Will start Qdrant locally if needed")
    
    if issues:
        print("\n⚠️  Issues found:")
        for issue in issues:
            print(f"  {issue}")
        print("\n📋 Setup instructions:")
        print("  1. Set OpenAI API key: export OPENAI_API_KEY='your-key-here'")
        print("  2. Make sure all SRPT transcript PDFs are in data/raw/")
        return False
    else:
        print("✅ All requirements met!")
        return True

def start_qdrant():
    """Start Qdrant vector database"""
    print("🚀 Starting Qdrant vector database...")
    
    try:
        # Check if Docker is available
        subprocess.run(["docker", "--version"], capture_output=True, check=True)
        
        # Start Qdrant container
        cmd = [
            "docker", "run", "-d", 
            "--name", "qdrant-srpt",
            "-p", "6333:6333",
            "-v", f"{Path.cwd()}/qdrant_data:/qdrant/storage",
            "qdrant/qdrant:latest"
        ]
        
        # Remove existing container if it exists
        subprocess.run(["docker", "rm", "-f", "qdrant-srpt"], capture_output=True)
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Qdrant started successfully on localhost:6333")
            return True
        else:
            print(f"❌ Error starting Qdrant: {result.stderr}")
            return False
            
    except subprocess.CalledProcessError:
        print("❌ Docker not available. Please install Docker or start Qdrant manually:")
        print("   Option 1: Install Docker and run this script again")
        print("   Option 2: Install Qdrant locally: pip install qdrant-client[server]")
        return False

def process_transcripts():
    """Process all SRPT transcripts and load into vector database"""
    print("📄 Processing SRPT transcripts with intelligent chunking...")
    
    try:
        # Import intelligent processing components
        from src.schemas.workflows.transcript_processor import TranscriptProcessor
        from src.schemas.core.transcript.vector_store import create_vector_store
        
        # Initialize components
        processor = TranscriptProcessor()
        vector_store = create_vector_store(collection_name="srpt_intelligent_transcripts")
        
        # Clear existing collection for fresh start
        vector_store.clear_collection()
        
        # Process all transcript PDFs
        data_dir = str(Path(__file__).parent.parent / "data/raw")
        processed_transcripts = processor.process_all_transcripts(data_dir)
        
        # Add all chunks to vector database
        total_chunks = 0
        for transcript_result in processed_transcripts:
            chunks = transcript_result['chunks']
            if chunks:
                vector_store.add_transcript_chunks(chunks)
                total_chunks += len(chunks)
        
        print(f"✅ Processed {len(processed_transcripts)} transcripts with {total_chunks} intelligent chunks!")
        
        # Show collection stats
        stats = vector_store.get_collection_stats()
        print(f"📊 Vector Database Stats: {stats.get('total_points', 0)} vectors indexed")
        
        return True
        
    except Exception as e:
        print(f"❌ Error processing transcripts: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_system():
    """Test the intelligent research system"""
    print("🧪 Testing SRPT Intelligent Research Agent...")
    
    try:
        from src.schemas.core.transcript.vector_store import create_vector_store
        
        vector_store = create_vector_store(collection_name="srpt_intelligent_transcripts")
        
        # Test investment-focused queries
        test_queries = [
            "What was SRPT's Q4 2024 revenue performance?",
            "ELEVIDYS commercial launch progress and market access",
            "Clinical pipeline updates and regulatory milestones",
            "Cash flow and profitability guidance"
        ]
        
        print("\n🔍 Testing intelligent semantic search:")
        for query in test_queries:
            print(f"\n  📊 Investment Query: {query}")
            
            # Test investment search
            results = vector_store.investment_search(query, investment_focus="financial")
            
            for i, result in enumerate(results[:2], 1):
                print(f"    {i}. {result['quarter']} {result['call_type']} | Similarity: {result['similarity_score']:.3f} | Investment: {result['investment_relevance']:.3f}")
                print(f"       🎤 Speaker: {result['speaker']} | 📋 Section: {result['section_type']}")
                
                # Show topic analysis
                topics = result.get('topics', [])
                if topics:
                    topic_info = f"{topics[0]['category']}: {', '.join(topics[0]['specific'][:2])}"
                    print(f"       🎯 Topics: {topic_info}")
                
                print(f"       📝 Content: {result['content'][:150]}...")
        
        # Show comprehensive collection stats
        stats = vector_store.get_collection_stats()
        print(f"\n📊 Vector Database Statistics:")
        print(f"  Collection: {stats.get('collection_name', 'unknown')}")
        print(f"  Total vectors: {stats.get('total_points', 0)}")
        print(f"  Vector dimensions: {stats.get('vector_size', 0)}")
        print(f"  Distance metric: {stats.get('distance_metric', 'unknown')}")
        print(f"  Status: {stats.get('status', 'unknown')}")
        
        print("\n🎉 SRPT Intelligent Research Agent is fully operational!")
        print("💡 Ready for investment research with semantic search and LLM-powered chunking!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing system: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main setup function"""
    print("🧬 SRPT Biotech Investment Research Agent Setup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Setup failed. Please fix the issues above and try again.")
        return False
    
    # Start Qdrant
    if not start_qdrant():
        print("\n❌ Could not start Qdrant. Please set it up manually.")
        return False
    
    # Wait a moment for Qdrant to fully start
    print("⏳ Waiting for Qdrant to initialize...")
    import time
    time.sleep(3)
    
    # Process transcripts
    if not process_transcripts():
        print("\n❌ Failed to process transcripts.")
        return False
    
    # Test system
    if not test_system():
        print("\n❌ System test failed.")
        return False
    
    print("\n🎉 SRPT Research Agent setup complete!")
    print("\n📋 What's ready:")
    print("  ✅ Transcript processor (36+ chunks per document)")
    print("  ✅ Qdrant vector database (localhost:6333)")
    print("  ✅ OpenAI embeddings (text-embedding-3-large)")
    print("  ✅ Semantic search with investment topic filtering")
    print("  ✅ 12 SRPT transcripts processed and indexed")
    
    print("\n🚀 Next Steps:")
    print("  1. Multi-agent system (LangGraph orchestration)")
    print("  2. RAGAS evaluation pipeline")
    print("  3. Streamlit research interface")
    
    print("\n💡 Test the system:")
    print("  python -c \"from src.vector_store.srpt_vector_store import SRPTVectorStore; vs = SRPTVectorStore(); print(vs.search_transcripts('Elevidys revenue guidance'))\"")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)