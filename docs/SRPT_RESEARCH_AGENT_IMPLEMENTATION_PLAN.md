# 🧬 **SRPT Biotech Investment Research Agent - Implementation Plan**

## **Executive Summary**

Building a sophisticated agentic RAG system for biotech investment research using SRPT transcripts as the primary data source. This system will leverage LangGraph for multi-agent orchestration, RAGAS for synthetic data generation and evaluation, and provide investment-grade insights through specialized financial, pipeline, regulatory, and competitive analysis agents.

**Key Innovation**: Using RAGAS to generate synthetic question-answer pairs from actual SRPT transcripts to create a robust golden test dataset for continuous evaluation and system improvement.

---

## **🎯 Core System Architecture**

### **Technical Stack**
- **LLMs**: GPT-4 (analysis), Claude-3.5-Sonnet (synthesis)
- **Embeddings**: OpenAI text-embedding-3-large
- **Vector Database**: Qdrant (local non-persistent) for transcript storage
- **Orchestration**: LangGraph for multi-agent workflows
- **Monitoring**: LangSmith for tracing and performance monitoring  
- **Evaluation**: RAGAS for synthetic data generation and evaluation
- **UI**: Streamlit for research interface

### **Agent Ecosystem**
```python
agents/
├── research_orchestrator.py      # LangGraph workflow coordination
├── pipeline_agent.py             # Drug development & clinical analysis
├── financial_agent.py            # Revenue, guidance, cash metrics
├── regulatory_agent.py           # FDA interactions, PDUFA dates
└── competitive_agent.py          # Market positioning analysis
```

---

## **Phase 1: Foundation & Data Infrastructure (Week 1)**

### **1.1 Enhanced Transcript Processing**
- [ ] **PDF Text Extraction & Cleaning** (`src/schemas/workflows/transcript_processor.py`)
  ```python
  class TranscriptProcessor(DocumentProcessor):
      def process_srpt_pdf_transcript(self, pdf_path: str):
          # Extract text from PDF using pdfplumber (already in dependencies)
          # Clean unwanted elements:
          #   - Page numbers and headers/footers
          #   - Data provider disclaimers
          #   - Attendee lists at document start
          # Parse earnings call structure: prepared remarks, Q&A
          # Extract speaker metadata: CEO, CFO, analysts
          return self.chunk_transcript_content(cleaned_text)
          
      def chunk_transcript_content(self, text: str):
          # PARAGRAPH-BASED chunking for presentation/opening remarks
          # Q&A EXCHANGE chunking for Q&A sections (question + complete answer)
          # Rich metadata: date, quarter, speaker, section_type
          return processed_chunks
  ```

- [ ] **Specific Chunking Strategy**
  - **Opening Remarks**: Paragraph-based chunking with speaker attribution
  - **Q&A Section**: Full exchange chunking (analyst question + management response)
  - **Metadata Extraction**: Date, quarter, speaker, section_type, topic_tags
  - **Dataset Scope**: 12 SRPT transcripts (Aug 2024 - Aug 2025) - **OPTIMAL SIZE** for prototype
    - Large enough for meaningful pattern recognition and evaluation
    - Small enough for rapid iteration and debugging  
    - Covers full annual cycle with quarterly earnings calls
    - Perfect for demonstrating seasonal trends and pipeline evolution
  - **Text cleaning**: Remove page numbers, disclaimers, attendee lists automatically

### **1.2 Qdrant Vector Database Setup**
- [ ] **Qdrant Local Setup** (`src/vector_store/transcript_embedder.py`)
  ```python
  from qdrant_client import QdrantClient
  from qdrant_client.models import Distance, VectorParams, PointStruct
  
  class SRPTVectorStore:
      def __init__(self):
          # Local non-persistent Qdrant instance
          self.client = QdrantClient(host="localhost", port=6333)
          self.collection_name = "srpt_transcripts"
          
      def setup_collection(self):
          self.client.create_collection(
              collection_name=self.collection_name,
              vectors_config=VectorParams(
                  size=3072,  # OpenAI text-embedding-3-large dimension
                  distance=Distance.COSINE
              )
          )
  
  chunk_metadata = {
      "document_id": "SRPT_Q3_2024_transcript",
      "date": "2024-11-07",
      "quarter": "Q3_2024", 
      "speaker": "CEO|CFO|Analyst",
      "section_type": "opening_remarks|qa_exchange", 
      "topic_tags": ["elevidys_launch", "financial_guidance", "pipeline"],
      "chunk_index": 5,  # Position within document
      "exchange_type": "question|answer"  # For Q&A sections
  }
  ```

- [ ] **Embedding Pipeline**
  - Process 12 SRPT transcripts (Aug 2024 - Aug 2025) with OpenAI text-embedding-3-large
  - Store embeddings with rich metadata in Qdrant local instance
  - Index by date, speaker, section_type for efficient filtering

### **1.3 Basic Retrieval Engine**
- [ ] **Hybrid Retrieval System** (`src/vector_store/retrieval_engine.py`)
  ```python
  class SRPTRetrievalEngine:
      def retrieve_context(self, query: str, filters: Dict):
          # Semantic similarity search
          # Metadata filtering (date range, speaker, topic)
          # Re-ranking by relevance and recency
          # Return top-k chunks with citation metadata
  ```

---

## **Phase 2: Multi-Agent Research System (Week 2)**

### **2.1 LangGraph Orchestration**
- [ ] **Research Orchestrator** (`src/agents/research_orchestrator.py`)
  ```python
  from langgraph import StateGraph, START, END
  
  class SRPTResearchOrchestrator:
      def create_research_workflow(self):
          workflow = StateGraph(ResearchState)
          
          # Core nodes
          workflow.add_node("query_understanding", self.understand_query)
          workflow.add_node("pipeline_analysis", PipelineAgent().analyze)
          workflow.add_node("financial_analysis", FinancialAgent().analyze)
          workflow.add_node("regulatory_analysis", RegulatoryAgent().analyze) 
          workflow.add_node("competitive_analysis", CompetitiveAgent().analyze)
          workflow.add_node("synthesis", self.synthesize_insights)
          
          # Conditional routing based on query type
          workflow.add_conditional_edges(
              "query_understanding",
              self.route_to_relevant_agents,
              {
                  "financial_only": ["financial_analysis"],
                  "pipeline_focus": ["pipeline_analysis", "regulatory_analysis"],
                  "comprehensive": ["financial_analysis", "pipeline_analysis", 
                                   "regulatory_analysis", "competitive_analysis"]
              }
          )
  ```

### **2.2 Specialized Research Agents**

#### **Pipeline Agent** (`src/agents/pipeline_agent.py`)
- [ ] **Drug Development Analysis**
  ```python
  class PipelineAgent:
      def analyze(self, query: str, context: List[str]) -> PipelineInsights:
          # Extract clinical trial updates
          # Track regulatory milestone progress  
          # Identify pipeline risk factors
          # Generate development timeline projections
  ```
  - **Focus Areas**: Elevidys launch progress, clinical trial updates, pipeline milestones
  - **Key Metrics**: Patient enrollment, trial endpoints, regulatory submissions

#### **Financial Agent** (`src/agents/financial_agent.py`)
- [ ] **Financial Metrics Extraction**
  ```python
  class FinancialAgent:
      def analyze(self, query: str, context: List[str]) -> FinancialInsights:
          # Extract revenue guidance and actuals
          # R&D spend allocation analysis
          # Cash runway and burn rate calculations
          # Partnership deal financial impact
  ```
  - **Focus Areas**: Revenue growth, margin expansion, cash management
  - **Key Metrics**: Net sales, gross margins, operating expenses, cash position

#### **Regulatory Agent** (`src/agents/regulatory_agent.py`)
- [ ] **Regulatory Intelligence**
  ```python
  class RegulatoryAgent:
      def analyze(self, query: str, context: List[str]) -> RegulatoryInsights:
          # Track FDA interaction timeline
          # Monitor PDUFA date approaches
          # Assess regulatory strategy effectiveness
          # Identify potential approval risks
  ```
  - **Focus Areas**: FDA communications, approval pathways, regulatory strategy
  - **Key Metrics**: PDUFA dates, CRL responses, label negotiations

#### **Competitive Agent** (`src/agents/competitive_agent.py`)
- [ ] **Market Positioning Analysis**
  ```python
  class CompetitiveAgent:
      def analyze(self, query: str, context: List[str]) -> CompetitiveInsights:
          # Assess competitive landscape mentions
          # Market opportunity sizing
          # Differentiation strategy analysis
          # Partnership/acquisition strategy
  ```
  - **Focus Areas**: Competitive threats, market dynamics, strategic positioning
  - **Key Metrics**: Market share, competitive advantages, partnership opportunities

### **2.3 State Management & Synthesis**
- [ ] **Research State Schema**
  ```python
  @dataclass
  class ResearchState:
      original_query: str
      query_classification: QueryType  # FINANCIAL, PIPELINE, REGULATORY, COMPETITIVE
      retrieved_context: List[TranscriptChunk]
      agent_insights: Dict[str, AgentInsights]
      synthesis_result: SynthesizedInsights
      confidence_scores: Dict[str, float]
  ```

---

## **Phase 3: RAGAS Integration & Evaluation (Week 3)**

### **3.1 Synthetic Data Generation**
- [ ] **RAGAS Test Set Generator** (`src/evaluation/ragas_generator.py`)
  ```python
  from ragas.testset import TestsetGenerator
  from ragas.llms import LangchainLLMWrapper
  
  class SRPTTestsetGenerator:
      def __init__(self, transcript_chunks: List[str]):
          self.generator = TestsetGenerator.from_langchain(
              generator_llm=LangchainLLMWrapper(ChatOpenAI(model="gpt-4")),
              critic_llm=LangchainLLMWrapper(ChatOpenAI(model="gpt-4")),
              embeddings=OpenAIEmbeddings()
          )
          
      def generate_investment_questions(self, num_questions: int = 200):
          # Generate diverse investment research questions
          # Distribute across complexity levels and topics
          return self.generator.generate_with_langchain_docs(
              documents=self.transcript_chunks,
              test_size=num_questions,
              distributions={
                  "simple": 0.25,      # "What was SRPT's Q3 revenue?"
                  "reasoning": 0.35,   # "How does Elevidys launch impact 2024 guidance?"
                  "multi_context": 0.25, # "Compare pipeline progress across quarters"  
                  "conditional": 0.15  # "If Elevidys faces competition, what's Plan B?"
              }
          )
  ```

### **3.2 Investment-Focused Question Categories**
- [ ] **Five Core Investment Themes for RAGAS Generation**
  ```python
  INVESTMENT_THEMES = {
      'financial_performance': {
          'templates': [
              "What was SRPT's {metric} for {time_period}?",
              "How did management explain the {change} in {metric}?",
              "What financial guidance did SRPT provide for {time_period}?",
              "What factors drove the {increase/decrease} in {financial_metric}?"
          ],
          'metrics': ['revenue', 'gross_margin', 'operating_expenses', 'cash_position', 'burn_rate']
      },
      'clinical_pipeline': [
          "What clinical trial updates did SRPT provide for {drug_name}?",
          "What are the key regulatory milestones for {drug_name}?", 
          "How did SRPT address {clinical_risk} concerns?",
          "What patient enrollment progress was reported for {trial_name}?"
      ],
      'commercial_strategy': [
          "How is the {drug_name} commercial launch progressing?",
          "What pricing strategy did SRPT discuss for {drug_name}?",
          "How is SRPT addressing market access challenges?",
          "What competitive threats did management acknowledge?"
      ],
      'partnerships_bd': [
          "What partnership opportunities did SRPT discuss?",
          "How does the {partnership} impact SRPT's strategy?",
          "What business development priorities did management outline?",
          "How will {collaboration} affect SRPT's financials?"
      ],
      'risk_assessment': [
          "What regulatory risks did SRPT identify for {drug_name}?",
          "How is SRPT mitigating {specific_risk}?",
          "What competitive threats does SRPT face in {indication}?",
          "What contingency plans did management discuss?"
      ]
  }
  ```

### **3.3 Golden Dataset Management**
- [ ] **Dataset Curation & Validation** (`src/evaluation/golden_dataset.py`)
  ```python
  class GoldenDatasetManager:
      def curate_high_quality_samples(self, generated_samples):
          # Filter for investment relevance
          # Validate factual accuracy against transcripts
          # Balance across financial/pipeline/regulatory questions
          # Expert review for complex reasoning questions
          
      def version_control_dataset(self):
          # Track dataset versions with git-like versioning
          # Maintain backward compatibility for benchmarking
          # Document dataset evolution and improvements
  ```

### **3.4 Evaluation Pipeline with Recommended Frequency**
- [ ] **RAGAS Evaluation Suite** (`src/evaluation/evaluation_pipeline.py`)
  ```python
  from ragas import evaluate
  from ragas.metrics import (
      answer_relevancy, faithfulness, context_recall, 
      context_precision, answer_correctness
  )
  
  class SRPTEvaluationPipeline:
      def run_comprehensive_evaluation(self, test_dataset):
          results = evaluate(
              dataset=test_dataset,
              metrics=[
                  answer_relevancy,      # Is answer relevant to investment question?
                  faithfulness,          # Is answer grounded in transcript data?
                  context_recall,        # Did we retrieve all relevant context?
                  context_precision,     # How precise was our retrieval?
                  answer_correctness,    # Factual accuracy assessment
                  self.investment_relevance_metric  # Custom metric
              ]
          )
          return self.generate_evaluation_report(results)
  ```

- [ ] **Recommended Evaluation Frequency**
  ```python
  EVALUATION_SCHEDULE = {
      'development_phase': {
          'frequency': 'daily',
          'purpose': 'Rapid iteration and system tuning',
          'test_size': 50,  # Smaller for speed
          'focus': 'Core functionality and basic accuracy'
      },
      'production_phase': {
          'frequency': 'weekly', 
          'purpose': 'Continuous performance monitoring',
          'test_size': 100,  # Comprehensive coverage
          'focus': 'Performance drift detection'
      },
      'event_driven': {
          'trigger': 'new_transcript_added',
          'purpose': 'Assess impact of new data on system performance', 
          'test_size': 75,
          'focus': 'Retrieval quality and answer consistency'
      },
      'comprehensive_review': {
          'frequency': 'monthly',
          'purpose': 'Deep quality assessment with manual review',
          'test_size': 200,  # Full dataset coverage
          'focus': 'Investment insight quality and factual accuracy'
      }
  }
  ```

### **3.5 Custom Investment Metrics**
- [ ] **Domain-Specific Evaluation Metrics**
  ```python
  class InvestmentRelevanceMetric:
      def evaluate_investment_value(self, question, answer, context):
          # Assess if answer provides actionable investment insights
          # Check for quantitative data (revenues, timelines, risks)
          # Validate competitive intelligence accuracy
          # Score strategic significance of insights
  ```

---

## **Phase 4: User Interface & Deployment (Week 4)**

### **4.1 Streamlit Research Interface**
- [ ] **Main Dashboard** (`src/ui/research_dashboard.py`)
  ```python
  import streamlit as st
  
  def main_research_interface():
      st.title("🧬 SRPT Investment Research Agent")
      
      # Query input with suggestion templates
      query = st.text_area("Research Question", 
                          placeholder="e.g., How is the Elevidys launch progressing?")
      
      # Filters for transcript selection
      date_range = st.date_input("Date Range")
      speaker_filter = st.multiselect("Speakers", ["CEO", "CFO", "All"])
      
      # Research execution with progress tracking
      if st.button("Analyze"):
          with st.spinner("Running multi-agent analysis..."):
              results = orchestrator.research(query, filters)
              display_research_results(results)
  ```

- [ ] **Results Visualization**
  ```python
  def display_research_results(results):
      # Executive summary with key insights
      st.subheader("🎯 Key Insights")
      st.write(results.synthesis.executive_summary)
      
      # Agent-specific findings with confidence scores
      tabs = st.tabs(["Financial", "Pipeline", "Regulatory", "Competitive"])
      
      # Supporting evidence with transcript citations
      st.subheader("📄 Supporting Evidence")
      for citation in results.citations:
          st.expander(f"Q{citation.quarter} {citation.speaker}").write(citation.text)
  ```

### **4.2 Advanced Features**
- [ ] **Query Suggestions**
  - Template-based query generation for common investment questions
  - Query auto-completion based on transcript content
  - Saved query history and favorites

- [ ] **Interactive Visualizations**
  - Timeline charts for drug development milestones
  - Financial metric trends across quarters
  - Competitive landscape positioning maps

### **4.3 Monitoring & Analytics**
- [ ] **LangSmith Integration**
  ```python
  # Track query patterns and response quality
  @trace_langsmith
  def research_query(query: str):
      # Log query classification accuracy
      # Monitor agent execution times
      # Track user satisfaction scores
      # Measure retrieval relevance
  ```

- [ ] **Performance Dashboard**
  - Real-time evaluation metrics from RAGAS
  - Query success rates and user feedback
  - System performance and latency monitoring
  - Agent contribution analysis

---

## **🚀 Deployment & Production Considerations**

### **5.1 Production Architecture**
- [ ] **Scalable Infrastructure**
  ```yaml
  # docker-compose.yml
  services:
    research-api:
      build: .
      ports: ["8000:8000"]
      depends_on:
        - qdrant
    
    qdrant:
      image: qdrant/qdrant:latest
      ports: ["6333:6333"]
      volumes:
        - ./qdrant_data:/qdrant/storage
      
    redis-cache:
      image: redis:latest
      ports: ["6379:6379"]
      
    monitoring:
      image: langsmith/langsmith:latest
  ```

### **5.2 Data Pipeline Automation**
- [ ] **Automated Transcript Processing**
  - Webhook integration for new SRPT transcript releases
  - Automated chunking and embedding pipeline
  - Vector database incremental updates

### **5.3 Continuous Evaluation**
- [ ] **Automated Quality Monitoring**
  ```python
  class ContinuousEvaluationPipeline:
      def run_daily_evaluation(self):
          # Generate new test questions from recent transcripts
          # Run evaluation against golden dataset
          # Monitor performance drift over time
          # Alert on quality regressions
  ```

---

## **📊 Success Metrics & KPIs**

### **System Performance**
- **Retrieval Quality**: Context recall > 0.85, Context precision > 0.80
- **Answer Quality**: Faithfulness > 0.90, Answer relevancy > 0.85
- **Response Time**: < 10 seconds for comprehensive multi-agent analysis
- **Accuracy**: > 90% factual accuracy on financial metrics and dates

### **Investment Research Value**
- **Coverage**: Answer 95% of common investment research questions
- **Insight Quality**: Generate actionable insights not obvious from reading transcripts
- **Citation Accuracy**: 100% accurate transcript citation and attribution
- **User Satisfaction**: > 4.5/5 rating from investment professionals

---

## **🎯 Next Steps & Decision Points**

### **Immediate Actions Required**
1. ✅ **SRPT transcript data format confirmed**: PDF format, need text cleaning
2. ✅ **Vector database selected**: Qdrant local non-persistent
3. **Set up OpenAI/Anthropic API access for development**
4. ✅ **Investment question themes defined**: 5 core investment themes specified

### **Implementation Ready - Key Specifications Confirmed**
- ✅ **Dataset scope**: 12 SRPT transcripts (Aug 2024 - Aug 2025)
- ✅ **Chunking strategy**: Paragraph-based for opening remarks, Q&A exchange-based for Q&A
- ✅ **Text cleaning**: Remove page numbers, disclaimers, attendee lists
- ✅ **Evaluation frequency**: Daily (dev), Weekly (production), Event-driven, Monthly deep review
- ✅ **UI choice**: Streamlit prototype
- ✅ **Vector DB**: Qdrant local setup

---

## **💡 Future Enhancements**

### **Phase 5: Multi-Company Expansion**
- Extend to other biotech companies (GILD, BIIB, AMGN)
- Cross-company comparative analysis capabilities
- Industry trend identification and analysis

### **Phase 6: Advanced Analytics**
- Predictive modeling for clinical trial outcomes
- Sentiment analysis across management communications
- Risk assessment scoring with confidence intervals

### **Phase 7: Integration Ecosystem**
- Bloomberg Terminal integration
- Financial data provider APIs (FactSet, Refinitiv)
- CRM integration for investment team collaboration

**Ready to begin implementation - awaiting your approval and any clarification needs!** 🚀