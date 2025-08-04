"""
Test script for Prodigy HITL integration
"""

import requests
import json
import time
import subprocess
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_hitl_workflow():
    """
    Test the complete HITL workflow:
    1. Process document (which queues HITL tasks)
    2. Check HITL queue status
    3. Show how to use Prodigy for annotation
    """
    
    # Check for Prodigy license
    license_key = os.getenv("PRODIGY_LICENSE")
    if license_key:
        print(f"✓ Prodigy license found: {license_key[:8]}...")
    else:
        print("❌ No Prodigy license found in environment")
        return False
    
    # Step 1: Process a document to generate HITL tasks
    print("\n=== TESTING PRODIGY HITL INTEGRATION ===\n")
    print("1. Processing SRPT document to generate HITL tasks...")
    
    try:
        response = requests.post("http://localhost:8000/process-srpt-document")
        if response.status_code == 200:
            data = response.json()
            print("✓ Document processed successfully")
            
            # Check HITL results
            hitl_results = data.get('hitl_results', {})
            print(f"  Statement validation tasks queued: {hitl_results.get('statement_tasks_queued', 0)}")
            print(f"  Entity classification tasks queued: {hitl_results.get('entity_tasks_queued', 0)}")
            print(f"  Total statements extracted: {len(data.get('statements', []))}")
            
        else:
            print(f"✗ Document processing failed: {response.status_code}")
            print(response.json())
            return False
    except Exception as e:
        print(f"✗ Error processing document: {e}")
        return False
    
    # Step 2: Check HITL queue status
    print("\n2. Checking HITL queue status...")
    
    try:
        response = requests.get("http://localhost:8000/hitl-queue-status")
        if response.status_code == 200:
            queue_data = response.json()
            print("✓ HITL queue status retrieved")
            print(f"  Pending statement tasks: {queue_data.get('pending_statement_tasks', 0)}")
            print(f"  Pending entity tasks: {queue_data.get('pending_entity_tasks', 0)}")
            
            # Show sample tasks
            if queue_data.get('sample_statement_tasks'):
                print(f"\n  Sample Statement Tasks:")
                for task in queue_data['sample_statement_tasks']:
                    print(f"    - ID {task['id']}: {task['document_title']} ({task['statement_count']} statements)")
            
            if queue_data.get('sample_entity_tasks'):
                print(f"\n  Sample Entity Tasks:")
                for task in queue_data['sample_entity_tasks'][:3]:  # First 3
                    print(f"    - ID {task['id']}: '{task['entity_name']}' -> {task['predicted_type']}")
                    print(f"      Context: {task['context'][:100]}...")
            
            print(f"\n  Prodigy Commands to Run:")
            print(f"    Statement Validation: prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py")
            print(f"    Entity Classification: prodigy classify-entities financial_entities -F src/annotation/prodigy_recipes.py")
            print(f"    Queue Review: prodigy review-hitl hitl_review -F src/annotation/prodigy_recipes.py")
            
        else:
            print(f"✗ Failed to get queue status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"✗ Error checking queue status: {e}")
        return False
    
    # Step 3: Show how to run Prodigy (but don't actually run it in the test)
    print("\n3. Next Steps - Human Annotation with Prodigy:")
    print("   ")
    print("   Run these commands in separate terminals:")
    print("   ")
    print("   a) To validate statements:")
    print("      prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py")
    print("   ")
    print("   b) To classify entities:")
    print("      prodigy classify-entities financial_entities -F src/annotation/prodigy_recipes.py")
    print("   ")
    print("   c) To review queue status:")
    print("      prodigy review-hitl hitl_review -F src/annotation/prodigy_recipes.py")
    print("   ")
    print("   These will open Prodigy's web interface for human annotation.")
    
    return True

def test_database_creation():
    """Test that the HITL database is created correctly"""
    
    from src.annotation.prodigy_recipes import init_hitl_database
    
    print("=== TESTING HITL DATABASE CREATION ===")
    
    try:
        # Initialize database
        db_path = init_hitl_database()
        
        if Path(db_path).exists():
            print(f"✓ HITL database exists at: {db_path}")
            
            # Check database size and contents
            db_size = Path(db_path).stat().st_size
            print(f"  Database size: {db_size / 1024:.1f} KB")
            
            # Connect and check tables
            import sqlite3
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            print(f"  Tables: {', '.join(tables)}")
            
            # Check record counts
            if 'statement_validation' in tables:
                cursor.execute("SELECT COUNT(*) FROM statement_validation")
                stmt_count = cursor.fetchone()[0]
                print(f"  Statement validation records: {stmt_count}")
            
            if 'entity_classification' in tables:
                cursor.execute("SELECT COUNT(*) FROM entity_classification") 
                entity_count = cursor.fetchone()[0]
                print(f"  Entity classification records: {entity_count}")
            
            conn.close()
            return True
        else:
            print(f"✗ HITL database not found at: {db_path}")
            return False
            
    except Exception as e:
        print(f"✗ Database creation failed: {e}")
        return False

def main():
    """Run all HITL integration tests"""
    print("Testing Prodigy HITL Integration")
    print("=" * 50)
    
    # Check environment
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  WARNING: OPENAI_API_KEY not set")
    else:
        print(f"✓ OpenAI API key found: {api_key[:8]}...")
    
    results = []
    
    # Test 1: Database creation
    results.append(test_database_creation())
    
    # Test 2: HITL workflow
    results.append(test_hitl_workflow())
    
    # Summary
    print("\n" + "=" * 50)
    passed_tests = sum(results)
    total_tests = len(results)
    
    if passed_tests == total_tests:
        print("✅ All HITL integration tests passed!")
        print("\nTo start human annotation, run the Prodigy commands shown above.")
    else:
        print("❌ Some tests failed")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    main()