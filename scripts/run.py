#!/usr/bin/env python3
"""
🧬 SRPT Intelligent Research Agent - Quick Start

Run this script to get started with the SRPT research system.
"""

import os
import sys
from pathlib import Path

def main():
    print("🧬 SRPT Intelligent Research Agent")
    print("=" * 40)
    
    # Check for .env file
    if not Path(".env").exists() and not os.getenv("OPENAI_API_KEY"):
        print("⚠️  No .env file found and OPENAI_API_KEY not set")
        print("\n📋 Quick Setup:")
        print("1. Create .env file: echo 'OPENAI_API_KEY=your-key-here' > .env")
        print("2. Or export: export OPENAI_API_KEY='your-key-here'")
        print("3. Run again: python run.py")
        return
    
    print("\n🚀 Available Commands:")
    print("1. 🔧 Full Setup (process all transcripts)")
    print("2. 🧪 Test Processing (single transcript)")  
    print("3. 🔍 Demo Vector Search")
    print("4. 📚 View Documentation")
    
    try:
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            print("\n🔧 Running full setup...")
            os.system("cd scripts && uv run python setup_srpt_agent.py")
            
        elif choice == "2":
            print("\n🧪 Testing processing...")
            os.system("cd demos && uv run python test_with_openai.py")
            
        elif choice == "3":
            print("\n🔍 Running vector search demo...")
            os.system("cd demos && uv run python demo_vector_search.py")
            
        elif choice == "4":
            print("\n📚 Documentation available in docs/:")
            docs = list(Path("docs").glob("*.md"))
            for doc in sorted(docs):
                print(f"   📄 {doc.name}")
            print("\n💡 Start with: docs/USAGE.md")
            
        else:
            print("❌ Invalid choice")
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()