"""
Base Agent for SRPT Investment Research System

Provides common functionality for all specialized agents.
"""

from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

class BaseInvestmentAgent(ABC):
    """Base class for all investment research agents"""
    
    def __init__(
        self,
        name: str,
        description: str,
        vector_store=None,
                         llm_model: str = "gpt-4.1-mini"
    ):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            description: Agent role description  
            vector_store: Reference to vector database
            llm_model: OpenAI model to use
        """
        self.name = name
        self.description = description
        self.vector_store = vector_store
        self.llm = ChatOpenAI(
            model=llm_model,
            temperature=0,  # Deterministic for research consistency
            max_tokens=1000
        )
        
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return agent-specific system prompt"""
        pass
        
    @abstractmethod
    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process investment research query"""
        pass
        
    def search_transcripts(self, query: str, focus_area: str = None) -> List[Dict[str, Any]]:
        """
        Search transcript database with agent's focus
        
        Args:
            query: Search query
            focus_area: Investment focus area
            
        Returns:
            Relevant transcript chunks
        """
        if not self.vector_store:
            return []
            
        try:
            results = self.vector_store.investment_search(
                query=query,
                investment_focus=focus_area
            )
            return results[:5]  # Top 5 most relevant
        except Exception as e:
            print(f"⚠️  {self.name} search error: {str(e)}")
            return []
    
    def analyze_with_llm(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        """
        Use LLM to analyze transcript context and answer query
        
        Args:
            query: Investment research question
            context_chunks: Relevant transcript chunks
            
        Returns:
            LLM analysis response
        """
        # Prepare context from transcript chunks
        context_text = "\n\n".join([
            f"**{chunk.get('quarter', 'Unknown')} {chunk.get('call_type', 'Transcript')}** "
            f"(Similarity: {chunk.get('similarity_score', 0):.3f})\n"
            f"{chunk.get('content', 'No content')}"
            for chunk in context_chunks
        ])
        
        # Create messages
        messages = [
            SystemMessage(content=self.get_system_prompt()),
            HumanMessage(content=f"""
**Investment Research Query:** {query}

**Source Material from Earnings Transcripts:**
{context_text}

**Instructions for High-Fidelity Analysis:**

CRITICAL: Base your analysis strictly on the provided transcript sources. Use this format:

**📊 TRANSCRIPT FACTS:**
[Quote specific facts directly from sources with clear attribution - e.g., "According to Q3 2024 earnings call..."]

**🔍 INVESTMENT ANALYSIS:**
[Your interpretation and implications for investment decisions, clearly labeled as analysis]

**📋 SOURCE SUMMARY:**
[List which quarters/call types provided the evidence]

**⚠️ LIMITATIONS:**
[Note any gaps in data or areas requiring additional research]

Remember: 
- Distinguish between transcript facts and your analysis
- Attribute all claims to specific sources
- Avoid speculation beyond what the transcripts support
""")
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"❌ Analysis error: {str(e)}"
            
    def generate_summary(self, analyses: List[str]) -> str:
        """Generate summary of multiple analyses"""
        combined_text = "\n\n".join(analyses)
        
        messages = [
            SystemMessage(content=f"""You are the {self.name} agent. Synthesize multiple analyses into key investment insights."""),
            HumanMessage(content=f"""
Synthesize these analyses into 3-5 key investment insights:

{combined_text}

Focus on actionable conclusions for biotech investors.
""")
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"❌ Summary error: {str(e)}"