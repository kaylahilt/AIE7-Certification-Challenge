"""
Script to run the FastAPI application with proper environment setup
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def main():
    """Run the FastAPI application"""
    
    # Load environment variables
    load_dotenv()
    
    # Check for OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"✓ OpenAI API Key loaded: {api_key[:20]}...")
    else:
        print("⚠️  WARNING: OPENAI_API_KEY not found in environment")
        print("   The API will start but LLM features may not work")
    
    # Add src to Python path
    src_path = Path(__file__).parent.parent / "src"
    sys.path.insert(0, str(src_path))
    
    print("🚀 Starting Document Processing API...")
    
    # Import and run the API
    import uvicorn
    uvicorn.run(
        "api.document_api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to True for development
        log_level="info"
    )

if __name__ == "__main__":
    main()