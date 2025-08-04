"""
Vector Store Integration for Biotech Transcript Processing

Intelligent vector database operations using Qdrant and OpenAI embeddings.
"""

import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import uuid
from datetime import datetime

# LangChain Qdrant integration
from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

# Qdrant client
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from .transcript_models import TranscriptChunk


class IntelligentVectorStore:
    """
    Intelligent vector store for biotech transcript chunks with semantic search
    """
    
    def __init__(
        self, 
        collection_name: str = "srpt_transcripts",
        qdrant_host: str = "localhost",
        qdrant_port: int = 6333,
        embedding_model: str = "text-embedding-3-large"
    ):
        """
        Initialize intelligent vector store
        
        Args:
            collection_name: Name of the Qdrant collection
            qdrant_host: Qdrant server host
            qdrant_port: Qdrant server port  
            embedding_model: OpenAI embedding model
        """
        self.collection_name = collection_name
        self.qdrant_host = qdrant_host
        self.qdrant_port = qdrant_port
        
        # Initialize OpenAI embeddings
        self.embeddings = OpenAIEmbeddings(
            model=embedding_model,
            dimensions=3072  # text-embedding-3-large dimensions
        )
        
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient(
            host=qdrant_host,
            port=qdrant_port
        )
        
        # Initialize LangChain Qdrant vector store
        self.vector_store = None
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Initialize Qdrant collection if it doesn't exist"""
        try:
            # Check if collection exists
            collections = self.qdrant_client.get_collections()
            collection_exists = any(
                col.name == self.collection_name 
                for col in collections.collections
            )
            
            if not collection_exists:
                print(f"🔧 Creating new Qdrant collection: {self.collection_name}")
                self.qdrant_client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=3072,  # text-embedding-3-large dimension
                        distance=Distance.COSINE
                    )
                )
                print(f"✅ Collection '{self.collection_name}' created successfully")
            else:
                print(f"✅ Using existing collection: {self.collection_name}")
            
            # Initialize LangChain vector store
            self.vector_store = QdrantVectorStore(
                client=self.qdrant_client,
                collection_name=self.collection_name,
                embedding=self.embeddings
            )
            
        except Exception as e:
            print(f"❌ Error initializing collection: {str(e)}")
            raise
    
    def add_transcript_chunks(self, chunks: List[TranscriptChunk]) -> List[str]:
        """
        Add intelligent transcript chunks to vector store
        
        Args:
            chunks: List of processed transcript chunks
            
        Returns:
            List of document IDs added to vector store
        """
        if not chunks:
            print("⚠️  No chunks provided to add")
            return []
        
        print(f"🔮 Adding {len(chunks)} intelligent chunks to vector store...")
        
        # Convert chunks to LangChain Documents
        documents = []
        for chunk in chunks:
            # Create rich metadata for semantic search
            metadata = {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "section_type": chunk.section_type,
                "speaker": chunk.speaker or "Unknown",
                "date": chunk.date,
                "quarter": chunk.quarter,
                "call_type": chunk.call_type,
                "text_length": len(chunk.text),
                "timestamp": datetime.now().isoformat()
            }
            
            # Add topic analysis to metadata
            if chunk.topic_analysis:
                for i, topic in enumerate(chunk.topic_analysis):
                    metadata[f"topic_{i}_category"] = topic.get('primary_category', 'unknown')
                    metadata[f"topic_{i}_relevance"] = topic.get('relevance_score', 0.0)
                    # Join specific topics as searchable text
                    specific_topics = topic.get('specific_topics', [])
                    if specific_topics:
                        metadata[f"topic_{i}_specific"] = ", ".join(specific_topics)
            
            # Add exchange type for Q&A chunks
            if chunk.exchange_type:
                metadata["exchange_type"] = chunk.exchange_type
            
            # Create LangChain Document
            doc = Document(
                page_content=chunk.text,
                metadata=metadata
            )
            documents.append(doc)
        
        try:
            # Add documents to vector store
            doc_ids = self.vector_store.add_documents(documents)
            print(f"✅ Successfully added {len(doc_ids)} chunks to vector store")
            
            # Log some statistics
            self._log_addition_stats(chunks)
            
            return doc_ids
            
        except Exception as e:
            print(f"❌ Error adding chunks to vector store: {str(e)}")
            raise
    
    def _log_addition_stats(self, chunks: List[TranscriptChunk]):
        """Log statistics about added chunks"""
        section_counts = {}
        topic_counts = {}
        
        for chunk in chunks:
            # Count sections
            section_counts[chunk.section_type] = section_counts.get(chunk.section_type, 0) + 1
            
            # Count topics
            if chunk.topic_analysis:
                for topic in chunk.topic_analysis:
                    category = topic.get('primary_category', 'unknown')
                    topic_counts[category] = topic_counts.get(category, 0) + 1
        
        print("📊 Addition Statistics:")
        print(f"  Sections: {dict(section_counts)}")
        print(f"  Topics: {dict(topic_counts)}")
    
    def semantic_search(
        self,
        query: str,
        k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None,
        score_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Intelligent semantic search with investment-focused results
        
        Args:
            query: Search query
            k: Number of results to return
            filter_metadata: Optional metadata filters
            score_threshold: Minimum similarity score
            
        Returns:
            List of search results with metadata and scores
        """
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        print(f"🔍 Performing semantic search: '{query}'")
        
        try:
            # Perform similarity search with scores
            results = self.vector_store.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter_metadata
            )
            
            # Process and format results
            formatted_results = []
            for doc, score in results:
                if score >= score_threshold:
                    result = {
                        "content": doc.page_content,
                        "metadata": doc.metadata,
                        "similarity_score": score,
                        "chunk_id": doc.metadata.get("chunk_id", "unknown"),
                        "speaker": doc.metadata.get("speaker", "Unknown"),
                        "section_type": doc.metadata.get("section_type", "unknown"),
                        "quarter": doc.metadata.get("quarter", "unknown"),
                        "topics": self._extract_topics_from_metadata(doc.metadata)
                    }
                    formatted_results.append(result)
            
            print(f"✅ Found {len(formatted_results)} relevant results (score >= {score_threshold})")
            return formatted_results
            
        except Exception as e:
            print(f"❌ Error performing semantic search: {str(e)}")
            raise
    
    def _extract_topics_from_metadata(self, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract topic information from metadata"""
        topics = []
        i = 0
        while f"topic_{i}_category" in metadata:
            topic = {
                "category": metadata.get(f"topic_{i}_category", "unknown"),
                "relevance": metadata.get(f"topic_{i}_relevance", 0.0),
                "specific": metadata.get(f"topic_{i}_specific", "").split(", ") if metadata.get(f"topic_{i}_specific") else []
            }
            topics.append(topic)
            i += 1
        return topics
    
    def investment_search(self, query: str, investment_focus: str = None) -> List[Dict[str, Any]]:
        """
        Investment-focused semantic search with category filtering
        
        Args:
            query: Investment research query
            investment_focus: Focus area (clinical, financial, regulatory, etc.)
            
        Returns:
            Investment-relevant search results
        """
        # Create investment-focused filter
        filter_metadata = {}
        if investment_focus:
            # This would need to be adjusted based on Qdrant's actual filtering syntax
            print(f"🎯 Focusing search on: {investment_focus}")
        
        # Perform semantic search
        results = self.semantic_search(
            query=query,
            k=10,  # Get more results for investment analysis
            filter_metadata=filter_metadata,
            score_threshold=0.6  # Lower threshold for investment exploration
        )
        
        # Rank by investment relevance
        investment_results = []
        for result in results:
            # Calculate investment relevance score
            investment_score = self._calculate_investment_relevance(result, query, investment_focus)
            result["investment_relevance"] = investment_score
            investment_results.append(result)
        
        # Sort by investment relevance
        investment_results.sort(key=lambda x: x["investment_relevance"], reverse=True)
        
        print(f"💰 Found {len(investment_results)} investment-relevant results")
        return investment_results[:5]  # Return top 5 most relevant
    
    def _calculate_investment_relevance(
        self, 
        result: Dict[str, Any], 
        query: str, 
        focus: str = None
    ) -> float:
        """Calculate investment relevance score"""
        base_score = result["similarity_score"]
        
        # Boost for investment-relevant sections
        section_boost = {
            "executive_summary": 0.2,
            "prepared_remarks": 0.1,
            "qa_exchange": 0.15
        }
        section_score = section_boost.get(result["section_type"], 0.0)
        
        # Boost for high-relevance topics
        topic_boost = 0.0
        for topic in result.get("topics", []):
            if topic["relevance"] > 0.8:
                topic_boost += 0.1
            if focus and topic["category"] == focus:
                topic_boost += 0.15
        
        return min(base_score + section_score + topic_boost, 1.0)
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector collection"""
        try:
            collection_info = self.qdrant_client.get_collection(self.collection_name)
            return {
                "collection_name": self.collection_name,
                "total_points": collection_info.points_count,
                "vector_size": collection_info.config.params.vectors.size,
                "distance_metric": collection_info.config.params.vectors.distance,
                "status": collection_info.status
            }
        except Exception as e:
            print(f"❌ Error getting collection stats: {str(e)}")
            return {}
    
    def clear_collection(self):
        """Clear all vectors from the collection (useful for testing)"""
        try:
            self.qdrant_client.delete_collection(self.collection_name)
            print(f"🗑️  Cleared collection: {self.collection_name}")
            self._initialize_collection()
        except Exception as e:
            print(f"❌ Error clearing collection: {str(e)}")
            raise


def create_vector_store(
    collection_name: str = "srpt_transcripts",
    qdrant_host: str = "localhost",
    qdrant_port: int = 6333
) -> IntelligentVectorStore:
    """
    Factory function to create vector store instance
    
    Args:
        collection_name: Qdrant collection name
        qdrant_host: Qdrant server host
        qdrant_port: Qdrant server port
        
    Returns:
        Configured IntelligentVectorStore instance
    """
    return IntelligentVectorStore(
        collection_name=collection_name,
        qdrant_host=qdrant_host,
        qdrant_port=qdrant_port
    )