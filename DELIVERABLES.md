AIE7 Certification Challenge<br>
Kayla Hiltermann<br>
August 5, 2025

LOOM: https://www.loom.com/share/e3ff6a4c00f74e7d8226f9741319d585

## Task 1: Defining your Problem and Audience

### 1. Description of the problem
The problem is that hedge fund portfolio managers are limited in ROI by the quantity and quality of investment analyses pitched by the investment team. 

### 2. Why this is a problem for your specific user
I am the user. This is a problem for me because these limitations require hiring of human investment analysts, whom are expensive and inherently limited in their humanness - biased, slow, diurnal. An agentic investment analyst can cover more data on more companies over larger periods of time, rapidly and iteratively reasoning on its own arguments to identify and explain, and resolve the flaws and risks in its investment pitch, using high fidelity confidence scores and other proprietary eval metrics.
Better, faster, cheaper, safer.


## Task 2: Propose a Solution

### 1. The proposed solution; how it will look at feel to the user

The proposed solution is to create a specialized Investment Research Agent system that meaningfully reduces that mount of research time from days to minutes. 

In this MVP, we only use a small subset of data - earnings transcripts of a single biotech company - to focus on the subjective nature of company commentary in publicly available conference calls. The ultimate goal is to roll this out for all companies and all sectors.

This system is composed of 4 agents
1. Orchestrator agent
2. Financial agent
3. Clinical agent
4. Competitive agent

The orchestrator agent seeks input from the other 3 agents to answer the query and combines the results into one cohesive response. By utilizing specialized sub-agents, each agent can query the vector database using its specific focus area, thereby improving the scope and quality of retrieval. Investing is truly a multi-disciplinary domain and therefore leveraging agentic systems that are also multi-disciplinary in nature aids in the synthesis aspect of the analysis-synthesis research loop.

This MVP is a lightweight chatbot using Streamlit as the UI. The user submits a query and receives a response. The next iteration is to add in a batch processing functionality to generate thorough due diligent investment reports without any prompting from the user. This will require much fine tuning and testing and addition of proprietary data sources, but ultimately the goal is for this agentic system to be my digital twin.

### 2. Tools used

- LLM: `GPT-4.1-mini`
- Embedding Model: `text-embedding-3-large`
- Orchestration: `LangGraph`
- Vector Database: `QDrant`
- Monitoring: `LangSmith`
- Evaluation: `RAGAS`
- User Interface: `Streamlit`
- Serving & Inference: `localhost`

### 3. Where do the agents live, and what are they for

The agents live in `src/agents/` and are set up using a mixture-of-experts (MoE) architecture for comprehensive biotech investment research. 

There are three specialized agents and one orchestrator agent:
1. `financial_agent.py`: This agent focuses on revenue analysis, profitability metrics, and guidance evaluation.
2. `clinical_agent.py`: This agent specializes in clinical trial results, regulatory milestones, and safety profiles.
3. `competitive_agent.py`: This agent analyzes market positioning, competitive threats, and strategic partnerships
4. `orchestrator.py`: This agent coordinates the entire workflow using LangGraph, distributing queries to relevant agents based on investment research type, then synthesizing multi-agent responses into comprehensive investment insights with confidence scoring and source attribution.

## Task 3: Dealing with the Data

### 1. Data sources & external APIs

Primary Data:
- `PDF Transcripts`: Raw corpus of investment content driving core investment insights.

Agent Tools:
- `Tavily`: News search for real-time biotech news, subset to only biotech news domains.
- `PolygonTickerNews`: Market-specific news updates
- `PubMed`: Clinical research and medical papers
- `arXiv`: Latest pre-print clinical research and medical papers

### 2. Default chunking strategy
Here we use an LLM-powered semantic boundary detection strategy to chunk our documents. The target chunk range is 300-800 characters, which typically is enough to capture a concept or claim but not too much to dilute it with other content.

Here is the procedure:

1. Pre-chunk: Split into 4000-char sections
2. LLM Analysis (`GPT-4.1-mini`): "Where should this text be divided for investment analysis?"
3. Semantic Scoring: Rate each potential boundary (0-1)
4. Boundary Selection: Choose splits that maximize meaning retention
5. Size Optimization: Ensure 300-800 char target range



## Task 4: End-to-End Agentic RAG Prototype

### 1. Local endpoint

`http://localhost:8501`

## Task 5: Creating a Golden Test Data Set

### 1. RAGAS assessment

| **Metric** | **Score** | 
|------------|-----------|
| **Answer Relevancy** | **0.925** | 
| **Faithfulness** | **0.650** | 
| **Context Recall** | **1.000** | 
| **Context Precision** | **1.000** | 
| **Answer Correctness** | **0.690** |


### 2. Conclusions

With perfect context recall, we can be confident that no relevant information is missed. Obviously this is only true with this small data set and likely will deteriorate with more data. The answer relevancy is also quite high at 0.925, indicating that the responses directly address the user queries. 

However, faithfulness proved to be the worst scoring metric largely due to the unstructuredness and subjectivity of the responses. Providing more structure has helped this score. 

Overall, this system is highly performant and effective. But its usability in the highly nuanced space of biotech investing requires further fine tuning on all aspects of this pipeline - data quality, retrieval techniques, prompt engineering, and eval metrics.


## Task 6: The Benefits of Advanced Retrieval

### 1. Retrieval techniques

This system implements multi-agent retrieval that allows for different specialized agents to retrieve data within its domain expertise.

- Financial Agent → Revenue, margins, guidance data
- Clinical Agent → Trial results, safety, efficacy data  
- Competitive Agent → Market positioning, competitive threats

Other retrieval techniques for this application:
- Temporal-Aware Retrieval: Reduces the risk of look-ahead bias, particularly in backtesting.
- Hierarchical Chunk Retrival: Financial metrics and clinical trial results often require surrounding context (e.g. methodology, comparisons, caveats) to be properly interpreted and reasoned with.
- Query Expansion with Domain Synonyms: There are so many different ways to say the same thing, so this could improve the context recall, although in this MVP that was not so much of an issue.


## Task 7: Assessing Performance

### 1. Compare performance of original vs advanced RAG

| **Metric** | **Basic RAG** | **Multi-Agent RAG** | **Improvement** |
|------------|---------------|---------------------|-----------------|
| **Answer Relevancy** | **0.609** | **0.936** | **+53.6%** 📈 |
| **Faithfulness** | **0.750** | **0.698** | **-6.9%** 📉 |
| **Context Recall** | **1.000** | **1.000** | **+0.0%** ➡️ |
| **Context Precision** | **1.000** | **1.000** | **+0.0%** ➡️ |
| **Answer Correctness** | **0.500** | **0.797** | **+59.2%** 📈 |

While there was meaningful improvement across Answer Correctness and Answer Relevancy, Faithfulness declined. I think this is because our outputs are largely subjective and unstructured, therefore making the RAGAS faithfulness metric misaligned with our personal goals. Developing custom eval metrics in the future is absolutely paramount to ensure the results meet the standard for investment use cases.

### 2. Future improvements

1. Chain-of-Thought Retrieval: This will further enable complex multi-step reasoning to better answer sophisticated investment questions. This should improve Answer Correctness and Answer Relevancy.

2. Hybrid Dense-Sparse Retrieval: Allows for semantic understand with exact term matching, which is especially important with highly technical terms like drug names.

3. Real-Time Data Integration: Enables current intelligence as new news and information comes out on a daily basis.