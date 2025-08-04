"""
FastAPI Document Processing API

Endpoints for uploading documents and processing them through the complete pipeline
"""

import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

# Import our processing pipeline
import sys
sys.path.append(str(Path(__file__).parent.parent))

from schemas.workflows.document_processor import DocumentProcessor
from schemas.core.entity_resolution import ENTITY_DEFINITIONS

# Import HITL functions
sys.path.append(str(Path(__file__).parent.parent))
from annotation.prodigy_recipes import get_pending_statement_tasks, get_pending_entity_tasks, init_hitl_database


app = FastAPI(
    title="Investment Analyst Document Processing API",
    description="Process financial documents and extract structured statements and entities",
    version="1.0.0"
)

# Global processor instance
processor = DocumentProcessor()


@app.get("/")
async def root():
    """
    Root endpoint with API overview and available endpoints
    """
    return {
        "message": "Investment Analyst Document Processing API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": {
                "method": "GET",
                "path": "/health",
                "description": "Check API health and system status"
            },
            "process_document": {
                "method": "POST", 
                "path": "/process-document",
                "description": "Upload and process a document (PDF, etc.)"
            },
            "process_srpt": {
                "method": "POST",
                "path": "/process-srpt-document", 
                "description": "Process the sample SRPT document"
            },
            "hitl_queue": {
                "method": "GET",
                "path": "/hitl-queue-status",
                "description": "Check HITL annotation queue status"
            },
            "entity_definitions": {
                "method": "GET",
                "path": "/entity-definitions",
                "description": "View known entity types and definitions"
            }
        },
        "documentation": {
            "interactive_docs": "/docs",
            "openapi_schema": "/openapi.json"
        },
        "next_steps": [
            "Visit /docs for interactive API documentation",
            "Use /health to verify system status", 
            "Try /process-srpt-document to test with sample data",
            "Check /hitl-queue-status for annotation tasks"
        ]
    }


@app.post("/process-document")
async def process_document(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Process uploaded document through complete pipeline
    
    Returns:
    - Document classification
    - Extracted statements with entities
    - Validation results
    - HITL requirements
    """
    
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.txt')):
        raise HTTPException(
            status_code=400, 
            detail="Only PDF and TXT files are supported"
        )
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
        # Write uploaded content to temp file
        content = await file.read()
        tmp_file.write(content)
        tmp_file_path = tmp_file.name
    
    try:
        # Process document through pipeline
        result = processor.process_document(tmp_file_path)
        
        # Convert to JSON-serializable format
        response_data = {
            "processing_status": "completed",
            "processing_timestamp": datetime.now().isoformat(),
            "document_info": {
                "filename": file.filename,
                "size_bytes": len(content),
                "document_id": result['document_id'].document_uuid,
                "title": result['document_id'].document_title,
                "company": result['document_id'].company_ticker,
                "document_type": result['document_id'].document_type.value if result['document_id'].document_type else None,
                "document_subtype": result['document_id'].document_subtype,
                "publication_date": result['document_id'].publication_date.isoformat() if result['document_id'].publication_date else None,
                "classification_confidence": "Not provided"  # Could add this to classifier
            },
            "statements": [
                {
                    "statement_id": stmt.statement_id,
                    "text": stmt.text,
                    "speaker": stmt.speaker,
                    "confidence": stmt.confidence,
                    "statement_type": stmt.statement_type,
                    "topics": stmt.topics,
                    "entities": [
                        {
                            "entity_name": entity.entity_name,
                            "entity_type": entity.entity_type,
                            "entity_id": entity.entity_id,
                            "confidence": entity.confidence,
                            "needs_validation": entity.needs_validation,
                            "resolved_primary_name": entity.resolved_primary_name
                        } for entity in stmt.entities
                    ],
                    "temporal_info": {
                        "temporal_expression": stmt.temporal_expression,
                        "date_range_start": stmt.date_range_start.isoformat() if stmt.date_range_start else None,
                        "date_range_end": stmt.date_range_end.isoformat() if stmt.date_range_end else None,
                        "temporal_confidence": stmt.temporal_confidence,
                        "temporal_precision": stmt.temporal_precision
                    }
                } for stmt in result['statements']
            ],
            "validation_summary": {
                "total_statements": len(result['statements']),
                "total_entities": sum(len(stmt.entities) for stmt in result['statements']),
                "unknown_entities": len(result['validation_results']['unknown_entities']),
                "unauthorized_entity_types": len(result['validation_results']['unauthorized_entity_types']),
                "low_confidence_statements": len([item for item in result['hitl_required'] if item['type'] == 'low_confidence_statement'])
            },
            "hitl_requirements": result['hitl_required'],
            "hitl_queued": result.get('hitl_queued', {}),
            "graph_updates": {
                "new_entities_added": 0,  # Placeholder for Neo4j integration
                "relationships_created": 0,  # Placeholder for Neo4j integration
                "status": "pending_implementation"
            }
        }
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )
    
    finally:
        # Clean up temporary file
        if os.path.exists(tmp_file_path):
            os.unlink(tmp_file_path)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    
    # Check if OpenAI API key is available
    api_key_status = "configured" if os.getenv("OPENAI_API_KEY") else "missing"
    
    return {
        "status": "healthy",
        "openai_api_key": api_key_status,
        "processor_ready": True,
        "known_entities": len(ENTITY_DEFINITIONS),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/entity-definitions")
async def get_entity_definitions():
    """Get all known entity definitions"""
    return {
        "entity_count": len(ENTITY_DEFINITIONS),
        "entities": {
            entity_id: {
                "entity_type": defn.entity_type.value,
                "primary_name": defn.current_primary_name,
                "aliases": defn.aliases,
                "description": defn.description
            }
            for entity_id, defn in ENTITY_DEFINITIONS.items()
        }
    }


@app.post("/process-srpt-document")
async def process_srpt_document():
    """
    Process the specific SRPT document for testing
    """
    
    # Check if the SRPT document exists
    srpt_path = "data/raw/SRPT - ET_AS_document_dated_03-08-2025.pdf"
    if not Path(srpt_path).exists():
        raise HTTPException(
            status_code=404,
            detail=f"SRPT document not found at {srpt_path}"
        )
    
    try:
        # Process the SRPT document
        result = processor.process_document(srpt_path)
        
        # Return similar structure as the general endpoint
        response_data = {
            "processing_status": "completed",
            "processing_timestamp": datetime.now().isoformat(),
            "document_info": {
                "filename": "SRPT - ET_AS_document_dated_03-08-2025.pdf",
                "document_id": result['document_id'].document_uuid,
                "title": result['document_id'].document_title,
                "company": result['document_id'].company_ticker,
                "document_type": result['document_id'].document_type.value if result['document_id'].document_type else None,
                "document_subtype": result['document_id'].document_subtype,
                "publication_date": result['document_id'].publication_date.isoformat() if result['document_id'].publication_date else None,
            },
            "text_extraction": {
                "character_count": len(result['document_text']),
                "preview": result['document_text'][:500] + "..." if len(result['document_text']) > 500 else result['document_text']
            },
            "statements_summary": {
                "total_count": len(result['statements']),
                "statements": [
                    {
                        "statement_id": stmt.statement_id,
                        "text": stmt.text[:100] + "..." if len(stmt.text) > 100 else stmt.text,
                        "speaker": stmt.speaker,
                        "confidence": stmt.confidence,
                        "entity_count": len(stmt.entities)
                    } for stmt in result['statements'][:10]  # Show first 10
                ]
            },
            "validation_summary": {
                "total_entities": sum(len(stmt.entities) for stmt in result['statements']),
                "unknown_entities": len(result['validation_results']['unknown_entities']),
                "hitl_items": len(result['hitl_required'])
            },
            "hitl_requirements": result['hitl_required'][:5],  # Show first 5 HITL items
            "hitl_queued": result.get('hitl_queued', {})
        }
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"SRPT document processing failed: {str(e)}"
        )


@app.get("/hitl-queue-status")
async def get_hitl_queue_status():
    """
    Get status of the human-in-the-loop annotation queue
    """
    try:
        init_hitl_database()
        
        # Get pending tasks
        pending_statements = get_pending_statement_tasks(limit=5)
        pending_entities = get_pending_entity_tasks(limit=10)
        
        return JSONResponse(content={
            "queue_status": "active",
            "pending_statement_tasks": len(pending_statements),
            "pending_entity_tasks": len(pending_entities),
            "sample_statement_tasks": [
                {
                    "id": task['id'],
                    "document_title": task['document_title'],
                    "statements_count": len(task['llm_statements'])
                } for task in pending_statements[:3]
            ],
            "sample_entity_tasks": [
                {
                    "id": task['id'],
                    "entity_name": task['entity_name'],
                    "llm_suggested_type": task['llm_suggested_type'],
                    "statement_preview": task['statement_text'][:100] + "..."
                } for task in pending_entities[:5]
            ],
            "prodigy_commands": {
                "validate_statements": "prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py",
                "classify_entities": "prodigy classify-entities financial_entities -F src/annotation/prodigy_recipes.py",
                "review_queue": "prodigy review-hitl hitl_review -F src/annotation/prodigy_recipes.py"
            }
        })
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get HITL queue status: {str(e)}"
        )


if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "document_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )