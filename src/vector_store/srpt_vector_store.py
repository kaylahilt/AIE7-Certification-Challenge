"""
SRPT Vector Database using Qdrant

Handles embedding and storage of SRPT transcript chunks with rich metadata
for investment research retrieval.
"""

import os
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

# Vector database
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, Filter, 
    FieldCondition, Range, MatchValue, MatchAny
)

# Embeddings
from openai import OpenAI

# Local imports - using standalone processor for now
import sys
sys.path.append(str(Path(__file__).parent.parent))
from test_transcript_processor import StandaloneTranscriptProcessor, TranscriptChunk


class SRPTVectorStore:
    """
    Qdrant-based vector store for SRPT transcript chunks
    """
    
    def __init__(self, host: str = "localhost", port: int = 6333):
        self.client = QdrantClient(host=host, port=port)
        self.collection_name = "srpt_transcripts"
        self.embedding_model = "text-embedding-3-large"
        self.embedding_dimension = 3072
        
        # Initialize OpenAI client (will use env var OPENAI_API_KEY)
        self.openai_client = OpenAI()
        
        print(f"Initializing SRPT Vector Store")
        print(f"Qdrant: {host}:{port}")
        print(f"Collection: {self.collection_name}")
        print(f"Embedding Model: {self.embedding_model}")
    
    def setup_collection(self, recreate: bool = False):
        """
        Create Qdrant collection with proper configuration
        """
        if recreate and self.client.collection_exists(self.collection_name):
            print(f"Deleting existing collection: {self.collection_name}")
            self.client.delete_collection(self.collection_name)
        
        if not self.client.collection_exists(self.collection_name):
            print(f"Creating collection: {self.collection_name}")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.embedding_dimension,
                    distance=Distance.COSINE
                )
            )
            print("✅ Collection created successfully")
        else:
            print("✅ Collection already exists")
            
        # Get collection info
        info = self.client.get_collection(self.collection_name)
        print(f"Collection info: {info.points_count} points, {info.vectors_count} vectors")
        
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI text-embedding-3-large
        """
        try:
            response = self.openai_client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"❌ Error generating embedding: {str(e)}")
            raise
    
    def embed_transcript_chunks(self, chunks: List[TranscriptChunk]) -> List[Dict[str, Any]]:
        """
        Generate embeddings for all transcript chunks
        """
        print(f"Generating embeddings for {len(chunks)} chunks...")
        
        embedded_chunks = []
        
        for i, chunk in enumerate(chunks):
            try:
                # Generate embedding
                embedding = self.embed_text(chunk.text)
                
                # Create point data
                point_data = {
                    'id': str(uuid.uuid4()),
                    'vector': embedding,
                    'payload': {
                        # Core chunk data
                        'chunk_id': chunk.chunk_id,
                        'document_id': chunk.document_id,
                        'chunk_index': chunk.chunk_index,
                        'text': chunk.text,
                        'text_length': len(chunk.text),
                        
                        # Section metadata
                        'section_type': chunk.section_type,
                        'speaker': chunk.speaker or "unknown",
                        'exchange_type': chunk.exchange_type,
                        
                        # Temporal metadata
                        'date': chunk.date,
                        'quarter': chunk.quarter,
                        'call_type': chunk.call_type,
                        
                        # Investment topics
                        'topic_tags': chunk.topic_tags,
                        'topic_count': len(chunk.topic_tags),
                        
                        # For filtering and search
                        'has_financial_content': 'financial_guidance' in chunk.topic_tags,
                        'has_pipeline_content': 'clinical_pipeline' in chunk.topic_tags,
                        'has_elevidys_content': 'elevidys_launch' in chunk.topic_tags,
                        'has_safety_content': 'safety_events' in chunk.topic_tags
                    }
                }
                
                embedded_chunks.append(point_data)
                
                if (i + 1) % 5 == 0:
                    print(f"  Processed {i + 1}/{len(chunks)} chunks")
                    
            except Exception as e:
                print(f"❌ Error processing chunk {i}: {str(e)}")
                continue
                
        print(f"✅ Generated {len(embedded_chunks)} embeddings")
        return embedded_chunks
    
    def add_transcript_to_collection(self, transcript_result: Dict[str, Any]):
        """
        Add a processed transcript to the vector collection
        """
        metadata = transcript_result['metadata']
        chunks = transcript_result['chunks']
        
        print(f"Adding transcript to collection: {metadata.document_id}")
        print(f"  Date: {metadata.date}")
        print(f"  Call Type: {metadata.call_type}")
        print(f"  Chunks: {len(chunks)}")
        
        # Generate embeddings
        embedded_chunks = self.embed_transcript_chunks(chunks)
        
        if not embedded_chunks:
            print("❌ No chunks to add")
            return
            
        # Create points for Qdrant
        points = []
        for chunk_data in embedded_chunks:
            point = PointStruct(
                id=chunk_data['id'],
                vector=chunk_data['vector'],
                payload=chunk_data['payload']
            )
            points.append(point)
            
        # Batch upload to Qdrant
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            print(f"✅ Successfully added {len(points)} points to collection")
            
        except Exception as e:
            print(f"❌ Error adding points to collection: {str(e)}")
            raise
    
    def search_transcripts(
        self, 
        query: str, 
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Semantic search with optional metadata filtering
        """
        print(f"Searching for: '{query}' (limit: {limit})")
        
        # Generate query embedding
        query_embedding = self.embed_text(query)
        
        # Build filters
        search_filter = None
        if filters:
            conditions = []
            
            # Date range filter
            if 'date_from' in filters or 'date_to' in filters:
                date_condition = {}
                if 'date_from' in filters:
                    date_condition['gte'] = filters['date_from']
                if 'date_to' in filters:
                    date_condition['lte'] = filters['date_to']
                conditions.append(
                    FieldCondition(key="date", range=Range(**date_condition))
                )
            
            # Call type filter
            if 'call_types' in filters:
                conditions.append(
                    FieldCondition(key="call_type", match=MatchAny(any=filters['call_types']))
                )
            
            # Section type filter
            if 'section_types' in filters:
                conditions.append(
                    FieldCondition(key="section_type", match=MatchAny(any=filters['section_types']))
                )
            
            # Speaker filter
            if 'speakers' in filters:
                conditions.append(
                    FieldCondition(key="speaker", match=MatchAny(any=filters['speakers']))
                )
            
            # Topic filters
            if 'must_have_topics' in filters:
                for topic in filters['must_have_topics']:
                    conditions.append(
                        FieldCondition(key=f"has_{topic}_content", match=MatchValue(value=True))
                    )
            
            if conditions:
                search_filter = Filter(must=conditions)
        
        # Perform search
        try:
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=search_filter,
                limit=limit,
                with_payload=True
            )
            
            # Format results
            formatted_results = []
            for result in search_results:
                formatted_result = {
                    'score': result.score,
                    'chunk_id': result.payload['chunk_id'],
                    'document_id': result.payload['document_id'],
                    'text': result.payload['text'][:500] + "..." if len(result.payload['text']) > 500 else result.payload['text'],
                    'full_text': result.payload['text'],
                    'section_type': result.payload['section_type'],
                    'speaker': result.payload['speaker'],
                    'date': result.payload['date'],
                    'quarter': result.payload['quarter'],
                    'call_type': result.payload['call_type'],
                    'topic_tags': result.payload['topic_tags']
                }
                formatted_results.append(formatted_result)
            
            print(f"✅ Found {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            print(f"❌ Search error: {str(e)}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection
        """
        try:
            info = self.client.get_collection(self.collection_name)
            
            # Get sample of payloads to analyze
            sample_points = self.client.scroll(
                collection_name=self.collection_name,
                limit=100,
                with_payload=True
            )[0]
            
            # Analyze topics
            topic_counts = {}
            call_types = set()
            section_types = set()
            speakers = set()
            
            for point in sample_points:
                payload = point.payload
                
                # Topic analysis
                for topic in payload.get('topic_tags', []):
                    topic_counts[topic] = topic_counts.get(topic, 0) + 1
                    
                call_types.add(payload.get('call_type', 'unknown'))
                section_types.add(payload.get('section_type', 'unknown'))
                speakers.add(payload.get('speaker', 'unknown'))
            
            return {
                'total_points': info.points_count,
                'total_vectors': info.vectors_count,
                'top_topics': sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:10],
                'call_types': list(call_types),
                'section_types': list(section_types),
                'unique_speakers': len(speakers),
                'sample_speakers': list(speakers)[:10]
            }
            
        except Exception as e:
            print(f"❌ Error getting collection stats: {str(e)}")
            return {}
    
    def process_all_transcripts(self, transcripts_dir: str = "data/raw"):
        """
        Process and add all SRPT transcripts to the vector database
        """
        print(f"🚀 Processing all transcripts from: {transcripts_dir}")
        
        # Initialize transcript processor
        processor = StandaloneTranscriptProcessor()
        
        # Get all PDF files
        transcripts_path = Path(transcripts_dir)
        pdf_files = sorted(list(transcripts_path.glob("*.pdf")))
        
        print(f"Found {len(pdf_files)} PDF transcripts")
        
        successful_uploads = 0
        
        for pdf_file in pdf_files:
            try:
                print(f"\n📄 Processing: {pdf_file.name}")
                
                # Process transcript
                transcript_result = processor.process_srpt_pdf_transcript(str(pdf_file))
                
                # Add to vector database
                self.add_transcript_to_collection(transcript_result)
                
                successful_uploads += 1
                print(f"✅ Successfully processed: {pdf_file.name}")
                
            except Exception as e:
                print(f"❌ Error processing {pdf_file.name}: {str(e)}")
                continue
        
        print(f"\n🎉 Processing complete!")
        print(f"✅ Successfully uploaded: {successful_uploads}/{len(pdf_files)} transcripts")
        
        # Show collection stats
        stats = self.get_collection_stats()
        if stats:
            print(f"\n📊 Collection Statistics:")
            print(f"  Total points: {stats['total_points']}")
            print(f"  Call types: {', '.join(stats['call_types'])}")
            print(f"  Section types: {', '.join(stats['section_types'])}")
            print(f"  Top topics: {', '.join([f'{topic}({count})' for topic, count in stats['top_topics'][:5]])}")


# Example usage and testing
if __name__ == "__main__":
    # Initialize vector store
    vector_store = SRPTVectorStore()
    
    print("🔧 Setting up Qdrant collection...")
    vector_store.setup_collection(recreate=True)  # Fresh start
    
    # Check if we have OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key to continue")
        exit(1)
    
    print("🚀 Processing all SRPT transcripts...")
    vector_store.process_all_transcripts()
    
    print("\n🔍 Testing search functionality...")
    
    # Test searches
    test_queries = [
        "What was SRPT's revenue guidance for 2024?",
        "Elevidys commercial launch progress",
        "Clinical pipeline updates and regulatory milestones",
        "Safety events and adverse reactions"
    ]
    
    for query in test_queries:
        print(f"\n--- Search: {query} ---")
        results = vector_store.search_transcripts(query, limit=3)
        
        for i, result in enumerate(results, 1):
            print(f"  {i}. Score: {result['score']:.3f} | {result['section_type']} | {result['speaker']}")
            print(f"     {result['quarter']} - {result['text'][:150]}...")
            print(f"     Topics: {', '.join(result['topic_tags'])}")
    
    print("\n✅ Vector store setup and testing complete!")