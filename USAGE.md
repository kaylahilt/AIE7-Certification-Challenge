# 🧬 SRPT Intelligent Research Agent - Usage Guide

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Set your OpenAI API key
export OPENAI_API_KEY="your-key-here"

# Or create .env file in project root
echo "OPENAI_API_KEY=your-key-here" > .env
```

### 2. Run Complete Setup
```bash
cd scripts/
uv run python setup_srpt_agent.py
```

This will:
- ✅ Start Qdrant vector database  
- 🔬 Process all SRPT transcripts with intelligent chunking
- 🔮 Index chunks into vector database with embeddings
- 🧪 Test semantic search capabilities

### 3. Try Demos

#### Test Intelligent Processing
```bash
cd demos/
uv run python test_with_openai.py
```

#### Try Vector Search
```bash
cd demos/
uv run python demo_vector_search.py
```

## 📊 What You Get

### Intelligent Processing Pipeline
- **PDF Extraction**: Clean text from earnings call transcripts
- **LLM Chunking**: Context-aware chunking by speaker and topic
- **Topic Analysis**: Dynamic biotech categorization (clinical, financial, regulatory, etc.)
- **Vector Embeddings**: 3072-dimensional OpenAI embeddings for semantic similarity

### Investment Research Capabilities
- **Semantic Search**: Natural language queries on transcript content
- **Investment Focus**: Specialized search for financial insights
- **Rich Metadata**: Speaker attribution, section types, topic relevance scores
- **Temporal Context**: Quarter-based organization and date filtering

## 🎯 Example Queries

Try these research queries:
- "What was SRPT's Q4 revenue performance?"
- "ELEVIDYS commercial launch progress and market access"
- "Clinical pipeline updates and regulatory milestones"
- "Cash flow and profitability guidance"

## 📁 Directory Structure

```
📁 SRPT Research Agent/
├── 🔬 src/                    # Core processing engine
│   └── schemas/
│       ├── core/
│       │   ├── transcript/    # Intelligent transcript processing
│       │   ├── documents/     # Document management
│       │   ├── statements/    # Statement extraction
│       │   └── config/        # Configuration management
│       └── workflows/         # Processing orchestration
├── 🧪 demos/                  # Demo scripts and examples
├── 🔧 scripts/                # Setup and utility scripts
├── 📚 docs/                   # Documentation and guides
├── 📊 data/                   # Raw transcript data
└── 🧬 tests/                  # Test suites
```

## 🛠️ Advanced Usage

### Process Single Transcript
```python
from src.schemas.workflows.transcript_processor import TranscriptProcessor

processor = TranscriptProcessor()
result = processor.process_srpt_pdf_transcript("data/raw/transcript.pdf")

# Access chunks
chunks = result['chunks']
metadata = result['metadata']
```

### Direct Vector Search
```python
from src.schemas.core.transcript.vector_store import create_vector_store

vector_store = create_vector_store()
results = vector_store.investment_search("revenue guidance", investment_focus="financial")
```

## 📈 System Requirements

- **Python**: 3.11+
- **OpenAI API Key**: For LLM processing and embeddings
- **Docker**: For Qdrant vector database (or install locally)
- **Memory**: 4GB+ recommended for processing large transcripts

## 🎉 Ready for Production

The system is fully operational and ready to:
- Process 12+ SRPT earnings transcripts
- Provide intelligent investment research
- Scale to additional biotech companies
- Integrate with RAGAS for evaluation
- Support LangGraph multi-agent workflows