# 🤖 Multi-Agent Biotech Investment Research System

An advanced AI-powered investment research platform that uses specialized agents to analyze biotech companies and provide comprehensive investment insights.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Install dependencies
uv sync

# Setup environment variables
cp .env.example .env
# Edit .env with your API keys (see Environment Variables section)
```

### 2. Launch the Streamlit UI
```bash
# Start the interactive research interface
uv run streamlit run src/ui/streamlit_app.py
```

### 3. Run Research Queries
Open your browser to `http://localhost:8501` and ask investment research questions like:
- "What is the risk of Elevidys being pulled off the market due to safety concerns?"
- "Analyze the competitive landscape for gene therapy companies"
- "What are the financial prospects for SRPT in 2025?"

## 🏗️ System Architecture

### Multi-Agent Framework
- **Financial Agent** 💰: Revenue analysis, market dynamics, financial health
- **Clinical Agent** 🧬: Drug pipelines, clinical trials, regulatory approvals  
- **Competitive Agent** ⚔️: Market positioning, competitor analysis, strategic threats
- **Orchestrator**: Coordinates agents and synthesizes insights

### Advanced RAG Pipeline
- **Intelligent Document Processing**: PDF extraction with context-aware chunking
- **Vector Database**: Qdrant with OpenAI embeddings for semantic search
- **Multi-Agent Retrieval**: Specialized context retrieval per agent type
- **Synthesis Engine**: Combines agent analyses into unified investment insights

## 📁 Project Structure

```
├── src/
│   ├── agents/                 # Multi-agent system
│   │   ├── financial_agent.py  # Financial analysis specialist
│   │   ├── clinical_agent.py   # Clinical/regulatory specialist  
│   │   ├── competitive_agent.py # Market competition specialist
│   │   ├── orchestrator.py     # Agent coordination
│   │   └── tools/              # External data tools
│   ├── ui/                     # Streamlit interface
│   ├── evaluation/             # RAGAS evaluation system
│   ├── monitoring/             # LangSmith tracing
│   └── schemas/                # Data processing pipeline
├── scripts/                    # Utility scripts
├── docs/                       # Documentation
├── tests/                      # Test suite
└── data/
    ├── evaluation/             # RAGAS results
    └── hitl_queue.db          # Human-in-the-loop database
```

## 🔧 Key Features

### Multi-Agent Intelligence
- **Specialized Expertise**: Each agent focuses on specific investment domains
- **Tool Integration**: Real-time data from PubMed, ArXiv, Tavily News
- **Confidence Scoring**: Quantified confidence for each agent's analysis
- **Risk Assessment**: Automated risk likelihood scoring (0.0-1.0)

### Advanced Evaluation
- **RAGAS Integration**: Answer relevancy, faithfulness, context precision/recall
- **Performance Metrics**: 88.6% overall RAGAS score (+14.8% vs basic RAG)
- **Synthetic Data Generation**: Automated test case creation
- **Continuous Monitoring**: LangSmith tracing for production insights

### Professional UI
- **Risk Likelihood Display**: Visual risk indicators for investment queries
- **Agent Summary Cards**: Concise findings from each specialist
- **Expandable Details**: Full analysis available on demand
- **Real-time Processing**: Live updates during agent execution

## 🛠️ Environment Variables

Create a `.env` file with:
```bash
# Required API Keys
OPENAI_API_KEY=your-openai-api-key
LANGSMITH_API_KEY=your-langsmith-api-key
LANGSMITH_PROJECT=biotech-investment-research
TAVILY_API_KEY=your-tavily-api-key

# Optional Database
DB_PASSWORD=your-database-password
```

### API Key Setup Guide
- **OpenAI**: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- **LangSmith**: Get from [LangSmith](https://smith.langchain.com/) for monitoring
- **Tavily**: Get from [Tavily](https://tavily.com/) for real-time news

## 📊 Performance Results

Our multi-agent system significantly outperforms basic RAG:

| Metric | Basic RAG | Multi-Agent RAG | Improvement |
|--------|-----------|-----------------|-------------|
| **Overall Score** | 0.772 | 0.886 | +14.8% |
| **Answer Relevancy** | 0.609 | 0.936 | +53.6% |
| **Faithfulness** | 0.889 | 0.797 | -10.3% |
| **Context Recall** | 1.000 | 1.000 | 0.0% |
| **Context Precision** | 0.590 | 1.000 | +69.5% |
| **Answer Correctness** | 0.500 | 0.797 | +59.4% |

## 🧪 Testing & Evaluation

```bash
# Run RAGAS evaluation
uv run python src/evaluation/ragas_evaluator.py

# Test individual agents
uv run python tests/test_api.py
uv run python tests/test_document_pipeline.py

# Run full system tests
uv run python tests/test_llm_integration.py
```

## 🎯 Agent Tool Integration

Each agent has access to specialized tools:

### Financial Agent 💰
- **Tavily News**: Real-time financial news and earnings updates
- **PubMed**: Healthcare economics and market access research

### Clinical Agent 🧬  
- **PubMed**: Clinical trial data and medical research
- **ArXiv**: Pre-print research on gene therapy mechanisms

### Competitive Agent ⚔️
- **Tavily News**: Industry news and competitor updates  
- **PubMed**: Comparative effectiveness research

## 🚀 Production Features

### LangSmith Monitoring
- **Real-time Tracing**: Monitor agent workflows and performance
- **Error Tracking**: Automatic logging of failures and issues
- **Performance Analytics**: Latency, token usage, and cost tracking

### Scalable Architecture
- **Vector Database**: Qdrant for high-performance semantic search
- **Async Processing**: Non-blocking agent execution
- **Caching**: Intelligent caching for repeated queries
- **Rate Limiting**: API usage optimization

## 🔮 Future Enhancements

### Planned Improvements (Ranked by Impact)
1. **Fine-tuned Embedding Model**: Custom embeddings for biotech domain
2. **Advanced Retrieval Techniques**: Hypothetical document embeddings, multi-query retrieval
3. **Real-time Data Integration**: Live clinical trial updates, SEC filings
4. **Multi-company Analysis**: Cross-portfolio competitive intelligence
5. **Risk Modeling**: Quantitative risk assessment models

### Implementation Roadmap
- **Q1 2025**: Fine-tuned embeddings and advanced retrieval
- **Q2 2025**: Real-time data feeds and risk modeling
- **Q3 2025**: Multi-company portfolio analysis
- **Q4 2025**: Production deployment and scaling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Run tests: `uv run python -m pytest tests/`
4. Submit a pull request

## 📄 License

This project is part of the AIE7 Certification Challenge.

---

**🎯 Ready to revolutionize biotech investment research with AI agents!** 🚀