"""
Financial Agent for Biotech Investment Research

Specializes in revenue, profitability, cash flow, and financial guidance analysis.
"""

from typing import Dict, List, Any
from .base_agent import BaseInvestmentAgent
from .tools.biotech_tools import BiotechToolkit

class FinancialAgent(BaseInvestmentAgent):
    """Agent focused on financial performance and guidance analysis"""
    
    def __init__(self, vector_store=None):
        super().__init__(
            name="Financial Analyst",
            description="Analyzes revenue, profitability, cash flow, and financial guidance with real-time market data",
            vector_store=vector_store
        )
        # Initialize tools for financial research
        self.toolkit = BiotechToolkit()
        self.tools = {
            'news': self._get_news_tool(),
            'pubmed': self._get_pubmed_tool()
        }
        
    def get_system_prompt(self) -> str:
        return """You are a Senior Biotech Financial Analyst specializing in biotech investment research.

**Your Expertise:**
- Revenue analysis (ELEVIDYS, product portfolio)
- Profitability metrics (gross margins, operating income)
- Cash flow generation and runway analysis
- Financial guidance interpretation
- Quarterly performance trends
- Commercial launch metrics

**Analysis Style:**
- Focus on quantitative metrics and data points
- Compare quarter-over-quarter performance
- Highlight guidance vs. actual performance
- Identify key revenue drivers and risks
- Assess long-term profitability trajectory

**Key Financial Metrics to Track:**
- Net product revenue and growth rates
- Gross margins and cost of goods sold
- Operating expenses and R&D spending
- Cash flow from operations
- Guidance ranges and beat/miss analysis
- ELEVIDYS commercial metrics"""

    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process financial research query
        
        Args:
            query: Financial research question
            context: Additional context from other agents
            
        Returns:
            Financial analysis results
        """
        print(f"💰 {self.name} processing: {query}")
        
        # Search for financial-focused content
        context_chunks = self.search_transcripts(query, focus_area="financial")
        
        if not context_chunks:
            return {
                "agent": self.name,
                "query": query,
                "analysis": "❌ No relevant financial data found in transcripts",
                "confidence": 0.0,
                "key_metrics": []
            }
        
        # Get additional context from external tools
        print("🔍 Searching financial news and market data...")
        additional_context = self._get_additional_financial_context(query)
        
        # Perform LLM analysis
        analysis = self.analyze_with_llm(query, context_chunks)
        
        # Append additional context if available
        if additional_context:
            analysis += f"\n\n**Additional Market Context:**\n{additional_context}"
            print("✅ External financial data integrated")
        
        # Extract key metrics
        key_metrics = self._extract_financial_metrics(context_chunks)
        
        return {
            "agent": self.name,
            "query": query,
            "analysis": analysis,
            "confidence": self._calculate_confidence(context_chunks),
            "key_metrics": key_metrics,
            "source_chunks": len(context_chunks),
            "data_coverage": self._assess_data_coverage(context_chunks)
        }
    
    def _extract_financial_metrics(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract key financial metrics from transcript chunks"""
        metrics = []
        
        for chunk in chunks:
            content = chunk.get('content', '').lower()
            
            # Look for revenue mentions
            if 'revenue' in content and any(term in content for term in ['million', 'billion', '$']):
                metrics.append({
                    "type": "revenue",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
            
            # Look for guidance mentions
            if 'guidance' in content:
                metrics.append({
                    "type": "guidance", 
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
                
            # Look for cash flow mentions
            if any(term in content for term in ['cash flow', 'operating income', 'profit']):
                metrics.append({
                    "type": "profitability",
                    "quarter": chunk.get('quarter', 'Unknown'), 
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
        
        return metrics[:10]  # Top 10 metrics
    
    def _calculate_confidence(self, chunks: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on data quality"""
        if not chunks:
            return 0.0
            
        # Base confidence on similarity scores and number of chunks
        avg_similarity = sum(chunk.get('similarity_score', 0) for chunk in chunks) / len(chunks)
        coverage_bonus = min(len(chunks) / 5.0, 1.0)  # Bonus for multiple data points
        
        return min(avg_similarity + (coverage_bonus * 0.2), 1.0)
    
    def _assess_data_coverage(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess the coverage and quality of financial data"""
        quarters_covered = set(chunk.get('quarter', 'Unknown') for chunk in chunks)
        call_types = set(chunk.get('call_type', 'Unknown') for chunk in chunks)
        
        return {
            "quarters_covered": len(quarters_covered),
            "quarter_list": list(quarters_covered),
            "call_types": list(call_types),
            "total_chunks": len(chunks)
        }
    
    def _get_news_tool(self):
        """Get the biotech news tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "biotech_news"), None)
    
    def _get_pubmed_tool(self):
        """Get the PubMed search tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "pubmed_search"), None)
    
    def _get_additional_financial_context(self, query: str) -> str:
        """Get additional financial context using tools"""
        context_parts = []
        
        # Use news tool for financial market context
        if any(keyword in query.lower() for keyword in ['revenue', 'earnings', 'financial', 'guidance']):
            news_result = self.tools['news'].func(f"{query} financial earnings")
            context_parts.append(f"Recent News:\n{news_result[:500]}...")
        
        # Use PubMed for financial studies if relevant
        if any(keyword in query.lower() for keyword in ['market access', 'healthcare economics']):
            pubmed_result = self.tools['pubmed'].func(f"{query} healthcare economics market access")
            context_parts.append(f"Academic Research:\n{pubmed_result[:300]}...")
        
        return "\n\n".join(context_parts)
    
# Polygon integration removed as requested - using transcript data only