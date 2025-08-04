"""
Test script for the FastAPI document processing endpoints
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

BASE_URL = "http://localhost:8000"

def test_health_endpoint():
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health endpoint status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ API Status: {data.get('status')}")
            print(f"✓ OpenAI Status: {data.get('openai_status')}")
            return True
        else:
            print(f"✗ Health check failed: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API - is the server running?")
        return False
    except Exception as e:
        print(f"✗ Health check error: {e}")
        return False

def test_srpt_document_processing():
    """Test processing the SRPT document"""
    try:
        print("\n=== Testing SRPT Document Processing ===")
        
        response = requests.post(f"{BASE_URL}/process-srpt-document")
        print(f"SRPT processing status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✓ SRPT document processed successfully")
            
            # Display results
            print(f"\nDocument Info:")
            print(f"  Company: {data.get('document_info', {}).get('company_ticker')}")
            print(f"  Type: {data.get('document_info', {}).get('document_type')}")
            print(f"  Date: {data.get('document_info', {}).get('publication_date')}")
            print(f"  Title: {data.get('document_info', {}).get('document_title')}")
            
            print(f"\nProcessing Results:")
            print(f"  Text extracted: {data.get('text_length'):,} characters")
            print(f"  Statements found: {len(data.get('statements', []))}")
            print(f"  Total entities: {data.get('statements_summary', {}).get('total_entities', 0)}")
            
            # Show first few statements
            statements = data.get('statements', [])
            for i, stmt in enumerate(statements[:3]):
                print(f"\n  Statement {i+1}:")
                print(f"    Text: {stmt.get('text', '')[:100]}...")
                print(f"    Speaker: {stmt.get('speaker', 'unknown')}")
                print(f"    Confidence: {stmt.get('confidence', 0.0)}")
                print(f"    Entities: {len(stmt.get('entities', []))}")
            
            return True
        else:
            print(f"✗ SRPT processing failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ SRPT processing error: {e}")
        return False

def test_document_upload():
    """Test uploading a document"""
    try:
        print("\n=== Testing Document Upload ===")
        
        # Check if SRPT PDF exists
        pdf_path = Path("data/raw/SRPT - ET_AS_document_dated_03-08-2025.pdf")
        if not pdf_path.exists():
            print(f"✗ PDF file not found: {pdf_path}")
            return False
        
        # Upload the document
        with open(pdf_path, 'rb') as f:
            files = {'document': ('srpt.pdf', f, 'application/pdf')}
            response = requests.post(f"{BASE_URL}/process-document", files=files)
        
        print(f"Document upload status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Document uploaded and processed successfully")
            print(f"  Statements extracted: {len(data.get('statements', []))}")
            return True
        else:
            print(f"✗ Document upload failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Document upload error: {e}")
        return False

def start_api_server():
    """Start the API server in the background"""
    try:
        # Check if server is already running
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✓ API server is already running")
                return True
        except:
            pass
        
        print("Starting API server...")
        # Start the server in the background
        subprocess.Popen([
            "uv", "run", "python", "run_api.py"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Wait for server to start
        for i in range(10):
            time.sleep(2)
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=2)
                if response.status_code == 200:
                    print(f"✓ API server started (took {(i+1)*2} seconds)")
                    return True
            except:
                continue
        
        print("✗ Failed to start API server")
        return False
        
    except Exception as e:
        print(f"✗ Error starting API server: {e}")
        return False

def run_all_tests():
    """Run all API tests"""
    print("🚀 Starting API Tests")
    print("=" * 50)
    
    # Check environment
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not set")
        print("Some tests may fail without OpenAI API access")
    else:
        print("✓ OpenAI API key found")
    
    # Start server if needed
    if not start_api_server():
        print("❌ Cannot start API server. Tests aborted.")
        return False
    
    # Run tests
    results = []
    
    print("\n" + "-" * 30)
    results.append(("Health Check", test_health_endpoint()))
    
    print("\n" + "-" * 30)
    results.append(("SRPT Processing", test_srpt_document_processing()))
    
    print("\n" + "-" * 30)
    results.append(("Document Upload", test_document_upload()))
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST RESULTS SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, passed_test in results:
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{test_name}: {status}")
        if passed_test:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed!")
        return True
    else:
        print("⚠️  Some tests failed")
        return False

if __name__ == "__main__":
    run_all_tests()