"""
Test script for the document processing pipeline
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append('src')

from schemas.workflows.document_processor import DocumentProcessor

def test_document_processing():
    """
    Test the complete document processing pipeline with the SRPT document
    """
    print("=== TESTING DOCUMENT PROCESSING PIPELINE ===\n")
    
    # Check if PDF file exists
    pdf_path = "data/raw/SRPT - ET_AS_document_dated_03-08-2025.pdf"
    if not Path(pdf_path).exists():
        print(f"ERROR: PDF file not found at {pdf_path}")
        return
    
    # Initialize processor
    try:
        processor = DocumentProcessor()
        print("✓ Document processor initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize document processor: {e}")
        return
    
    # Test PDF text extraction
    try:
        text = processor.extract_text_from_file(pdf_path)
        print(f"✓ PDF text extraction successful ({len(text)} characters)")
        print(f"   Preview: {text[:200]}...")
    except Exception as e:
        print(f"✗ PDF text extraction failed: {e}")
        return
    
    # Test document classification
    try:
        doc_id = processor.classify_and_create_identifier(pdf_path, text)
        print(f"✓ Document classification successful")
        print(f"   Company: {doc_id.company_ticker}")
        print(f"   Type: {doc_id.document_type}")
        print(f"   Subtype: {doc_id.document_subtype}")
        print(f"   Date: {doc_id.publication_date}")
        print(f"   Title: {doc_id.document_title}")
    except Exception as e:
        print(f"✗ Document classification failed: {e}")
        return
    
    # Test statement extraction (with smaller sample for testing)
    try:
        # Use just first 2000 characters for testing
        sample_text = text[:2000]
        statements = processor.extractor.extract_statements_from_document(
            sample_text, doc_id, doc_id.publication_date
        )
        print(f"✓ Statement extraction successful ({len(statements)} statements)")
        
        for i, stmt in enumerate(statements[:2]):  # Show first 2
            print(f"   Statement {i+1}: {stmt.text[:50]}...")
            print(f"     Speaker: {stmt.speaker}")
            print(f"     Confidence: {stmt.confidence}")
            print(f"     Entities: {len(stmt.entities)}")
    except Exception as e:
        print(f"✗ Statement extraction failed: {e}")
        return
    
    print(f"\n✓ All pipeline components tested successfully!")

if __name__ == "__main__":
    # Set up environment
    if not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not found in environment")
        print("Please set it with: export OPENAI_API_KEY='your-key-here'")
        sys.exit(1)
    
    test_document_processing()