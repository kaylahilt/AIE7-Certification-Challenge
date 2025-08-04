AIE7 Certification Challenge

## Task 1: Defining your Problem and Audience

### 1. Description of the problem
The problem is that hedge fund portfolio managers are limited in ROI by the quantity and quality of investment analyses pitched by the investment team. 

### 2. Why this is a problem for your specific user
I am the user. This is a problem for me because these limitations require hiring of human investment analysts, whom are expensive and inherently limited in their humanness - biased, slow, diurnal. An agentic investment analyst can cover more data on more companies over larger periods of time, rapidly and iteratively reasoning on its own arguments to identify and explain, and resolve the flaws and risks in its investment pitch, using high fidelity confidence scores.
Better, faster, cheaper, safer.

Let me outline the role of an investment analyst for you. An investment analyst is responsible for the following tasks:

1. **Ramp coverage on new companies**<br>
- Build historical financial model using 10Q's and 10K's
- Research the market and/or industry in which the company participates in
- Build a market model quantifying market share capture by volume and price
- Identify assumptions made in market and financial model, and probabilistic distribution of possible values for each assumption
- Identify key revenue and expense drivers, both transient and ongoing, especially within the context of the assumptions made in the market and financial models.
- Forecast future financial model using range of assumptions in market and financial models
- Identify and quantify likelihood of biggests risks to the short, medium and long term across company, sector and macro categories.

2. **Monitor all news headlines for companies under coverage**<br>

3. **Track upcoming catalysts**<br>
This includes earnings releases, major conferences, regulatory overhangs, etc.

...

Claims extractor
What matters

## Task 2: Propose a Solution

### 1. The proposed solution; how it will look at feel to the user

### 2. Tools used

- LLM: 
- Embedding Model
- Orchestration
- Vector Database
- Monitoring
- Evaluation
- User Interface
- Serving & Inference

### 3. Where do the agents live, and what are they for

Document review agents, one for each 

## Task 3: Dealing with the Data

### 1. Data sources & external APIs
- Press Releases: newsfilter.io
- Experts: AlphaSense
- Broker Research: Bloomberg, AlphaSense
- Regulatory Filings: SEC API
- Transcripts: AlphaSense
- Investor Presentations: AlphaSense
- News Articles: STAT, Endpoints
- Scientific Literature: PubMed

(1) SRPT
(2) Duchenne Muscular Dystrophy
(3) Gene Therapy
(4) Rare Disease
(5) Pediatric
(6) Infusion

### 2. Default chunking strategy
- Temporal
- Document structure
- Headers
- Metadata: document type, date, author(s) or contributor(s)


## Task 4: End-to-End Agentic RAG Prototype

### 1. Local endpoint


## Task 5: Creating a Golden Test Data Set

### 1. RAGAS assessment

### 2. Conclusions


## Task 6: The Benefits of Advanced Retrieval

### 1. Retrieval techniques

### 2. Advanced retrieval test results


## Task 7: Assessing Performance

### 1. Compare performance of original vs advanced RAG

### 2. Future improvements


