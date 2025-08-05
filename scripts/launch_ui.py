#!/usr/bin/env python3
"""
Quick Streamlit UI Launcher for Biotech Investment Research
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

def main():
    """Launch the Streamlit UI with proper environment setup"""
    
    # Load environment variables
    load_dotenv()
    
    # Check for required API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        print("💡 Please add your OpenAI API key to .env")
        return
    
    # Path to the Streamlit app
    app_path = Path(__file__).parent / "src" / "ui" / "streamlit_app.py"
    
    print("🚀 Launching Biotech Investment Research UI...")
    print(f"📱 Access at: http://localhost:8501")
    print("🔑 Environment variables loaded")
    print("🔄 Starting Streamlit server...")
    print()
    print("📋 Instructions:")
    print("1. Click 'Initialize Research System' in the sidebar")
    print("2. Wait for the system to connect to the vector database")
    print("3. Enter your investment research query")
    print("4. Select analysis type and click 'Run Research'")
    print()
    
    # Launch Streamlit with optimized settings
    cmd = [
        sys.executable, "-m", "streamlit", "run", 
        str(app_path),
        "--server.port=8501",
        "--server.address=localhost",
        "--browser.serverAddress=localhost",
        "--server.headless=true",
        "--server.enableCORS=false",
        "--server.enableXsrfProtection=false"
    ]
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 Shutting down application...")
    except Exception as e:
        print(f"❌ Failed to launch application: {str(e)}")

if __name__ == "__main__":
    main()