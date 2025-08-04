# AI Investment Analyst - Document Processing Pipeline

A comprehensive system for processing financial documents using LLM-powered extraction, human-in-the-loop validation, and graph database storage.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Install dependencies
uv sync

# Setup Prodigy for HITL annotation
uv run python scripts/setup_prodigy.py

# Verify installation
uv run python tests/test_prodigy_integration.py
```

### 2. Start the API Server
```bash
uv run python scripts/run_api.py
```

### 3. Process Documents
```bash
# Process the sample SRPT document
curl -X POST "http://localhost:8000/process-srpt-document"

# Or upload your own document
curl -X POST "http://localhost:8000/process-document" \
  -F "document=@your-document.pdf"
```

### 4. Human Annotation with Prodigy
```bash
# Validate extracted statements
prodigy validate-statements financial_statements -F src/annotation/prodigy_recipes.py

# Classify entities
prodigy classify-entities financial_entities -F src/annotation/prodigy_recipes.py
```

## 📁 Project Structure

```
├── src/
│   ├── api/                    # FastAPI application
│   ├── annotation/             # Prodigy HITL recipes
│   ├── schemas/
│   │   ├── core/              # Core data processing
│   │   ├── integration/       # External integrations
│   │   └── workflows/         # End-to-end pipelines
├── scripts/                   # Utility scripts
│   ├── run_api.py            # Start API server  
│   └── setup_prodigy.py      # Install Prodigy
├── tests/                    # Test suite
├── docs/                     # Documentation
├── config/                   # YAML configurations
└── data/
    ├── raw/                  # Input documents
    └── hitl_queue.db        # HITL task database
```

## 🔧 Key Features

### Document Processing Pipeline
- **PDF Text Extraction**: Extract text from financial documents
- **LLM Classification**: Automatically identify document types
- **Statement Extraction**: Parse meaningful statements using OpenAI
- **Entity Recognition**: Identify and classify financial entities
- **Temporal Analysis**: Parse time references and date ranges

### Human-in-the-Loop (HITL)
- **Prodigy Integration**: Web-based annotation interface
- **Quality Control**: Validate LLM extractions
- **Entity Classification**: Human oversight for entity types
- **Confidence Thresholds**: Automatic queuing of low-confidence items

### API & Integration
- **FastAPI Server**: RESTful API for document processing
- **Real-time Processing**: Upload and process documents instantly
- **Queue Management**: Monitor HITL tasks and progress
- **Graph Database Ready**: Structured for Neo4j storage

## 📖 Documentation

- [Prodigy UI Guide](docs/PRODIGY_UI_GUIDE.md) - Complete guide to human annotation
- [Prodigy Setup](PRODIGY_SETUP.md) - Installation and configuration
- [Implementation Plan](docs/REVISED_IMPLEMENTATION_PLAN.md) - Technical architecture

## 🧪 Testing

```bash
# Run all tests
uv run python tests/test_document_pipeline.py
uv run python tests/test_llm_integration.py
uv run python tests/test_api.py
uv run python tests/test_prodigy_integration.py
```

## 🛠️ Configuration

### Environment Variables
Create a `.env` file with:
```bash
OPENAI_API_KEY=your-openai-api-key
PRODIGY_LICENSE=your-prodigy-license-key
```

### Statement Types & Topics
Configure in `config/statement_attributes.yaml`:
- Active statement types
- Topic categories  
- Validation rules
- Confidence thresholds

## 📊 Example Results

From processing the SRPT earnings call transcript:

**Document Classification:**
- Company: SRPT (Sarepta Therapeutics)
- Type: Earnings Call Transcript
- Date: 2025-03-08
- Statements Extracted: 10

**Sample Entities Found:**
- `SRP-9004` → drug_asset
- `ELEVIDYS` → drug_asset  
- `FDA` → org_regulator
- `LGMD type 2D` → disease

**HITL Tasks Generated:**
- 1 statement validation task
- 11 entity classification tasks

## 🎯 Current Status

✅ **Complete & Working:**
- PDF text extraction
- LLM-powered document classification  
- Statement extraction with confidence scoring
- Entity recognition and validation
- Prodigy HITL integration
- FastAPI web service
- SQLite task queue
- End-to-end pipeline

🚧 **Next Steps:**
- Neo4j graph database integration
- Batch document processing
- Advanced entity resolution
- ML model training pipeline

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Run tests: `uv run python tests/test_*`
4. Submit a pull request

## 📄 License

This project is part of the AIE7 Certification Challenge.

---

**Ready to process financial documents with AI + Human intelligence!** 🚀
