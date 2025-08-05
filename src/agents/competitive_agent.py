"""
Competitive Agent for SRPT Investment Research

Specializes in competitive positioning, market dynamics, and peer analysis.
"""

from typing import Dict, List, Any
from .base_agent import BaseInvestmentAgent
from .tools.biotech_tools import BiotechToolkit

class CompetitiveAgent(BaseInvestmentAgent):
    """Agent focused on competitive landscape and market positioning"""
    
    def __init__(self, vector_store=None):
        super().__init__(
            name="Competitive Intelligence Analyst",
            description="Analyzes competitive positioning, market dynamics, and peer comparisons with real-time news",
            vector_store=vector_store
        )
        # Initialize tools for competitive intelligence
        self.toolkit = BiotechToolkit()
        self.tools = {
            'news': self._get_news_tool(),
            'pubmed': self._get_pubmed_tool()
        }
        
    def get_system_prompt(self) -> str:
        return """You are a Senior Biotech Competitive Intelligence Analyst specializing in biotech investment research.

**Your Expertise:**
- Competitive landscape mapping (DMD, LGMD, gene therapy space)
- Market positioning analysis vs. peers
- Competitive advantages and differentiators
- Market share dynamics and expansion opportunities
- Pricing and market access strategies
- Competitive response analysis

**Analysis Focus:**
- Direct competitors in DMD/LGMD space
- Broader gene therapy competitive threats
- First-mover advantages and barriers to entry
- Competitive clinical trial comparisons
- Market access and payer dynamics
- Partnership and collaboration strategies

**Key Competitive Considerations:**
- ELEVIDYS market position vs. other DMD therapies
- Gene therapy platform advantages
- Regulatory pathway differentiation
- Manufacturing and supply chain advantages
- Intellectual property protection"""

    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process competitive research query
        
        Args:
            query: Competitive research question
            context: Additional context from other agents
            
        Returns:
            Competitive analysis results
        """
        print(f"⚔️ {self.name} processing: {query}")
        
        # Search for competitive-focused content
        context_chunks = self.search_transcripts(query, focus_area="competitive")
        
        if not context_chunks:
            return {
                "agent": self.name,
                "query": query,  
                "analysis": "❌ No relevant competitive data found in transcripts",
                "confidence": 0.0,
                "competitive_insights": []
            }
        
        # Get additional context from external tools
        print("🔍 Searching competitive intelligence sources...")
        additional_context = self._get_additional_competitive_context(query)
        
        # Perform LLM analysis
        analysis = self.analyze_with_llm(query, context_chunks)
        
        # Append additional context if available
        if additional_context:
            analysis += f"\n\n**Additional Competitive Intelligence:**\n{additional_context}"
            print("✅ External competitive data integrated")
        
        # Extract competitive insights
        competitive_insights = self._extract_competitive_insights(context_chunks)
        
        return {
            "agent": self.name,
            "query": query,
            "analysis": analysis,
            "confidence": self._calculate_confidence(context_chunks),
            "competitive_insights": competitive_insights,
            "source_chunks": len(context_chunks),
            "market_positioning": self._assess_market_positioning(context_chunks)
        }
    
    def _extract_competitive_insights(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract competitive insights from transcript chunks"""
        insights = []
        
        for chunk in chunks:
            content = chunk.get('content', '').lower()
            
            # Look for competitor mentions
            if any(term in content for term in ['competitor', 'competitive', 'market share', 'positioning']):
                insights.append({
                    "type": "competitive_positioning",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
            
            # Look for market dynamics
            if any(term in content for term in ['market', 'launch', 'access', 'payer']):
                insights.append({
                    "type": "market_dynamics",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
                
            # Look for differentiation factors
            if any(term in content for term in ['advantage', 'differentiat', 'unique', 'first']):
                insights.append({
                    "type": "differentiation",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
        
        return insights[:6]  # Top 6 insights
    
    def _assess_market_positioning(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess SRPT's market positioning from transcript data"""
        positioning_indicators = {
            "leadership_mentions": 0,
            "first_mover_advantages": 0,
            "competitive_concerns": 0,
            "market_expansion": 0
        }
        
        for chunk in chunks:
            content = chunk.get('content', '').lower()
            
            if any(term in content for term in ['leader', 'leading', 'pioneer']):
                positioning_indicators["leadership_mentions"] += 1
            if any(term in content for term in ['first', 'pioneer', 'advantage']):
                positioning_indicators["first_mover_advantages"] += 1
            if any(term in content for term in ['concern', 'challenge', 'threat']):
                positioning_indicators["competitive_concerns"] += 1
            if any(term in content for term in ['expand', 'growth', 'opportunity']):
                positioning_indicators["market_expansion"] += 1
        
        return positioning_indicators
    
    def _calculate_confidence(self, chunks: List[Dict[str, Any]]) -> float:
        """Calculate confidence based on competitive data quality"""
        if not chunks:
            return 0.0
            
        # Confidence based on similarity and competitive content
        avg_similarity = sum(chunk.get('similarity_score', 0) for chunk in chunks) / len(chunks)
        competitive_terms_bonus = 0.15 if any(
            term in chunk.get('content', '').lower() 
            for chunk in chunks 
            for term in ['competitive', 'market', 'position', 'advantage']
        ) else 0.0
        
        return min(avg_similarity + competitive_terms_bonus, 1.0)
    
    def _get_news_tool(self):
        """Get the biotech news tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "biotech_news"), None)
    
    def _get_pubmed_tool(self):
        """Get the PubMed search tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "pubmed_search"), None)
    
    def _get_additional_competitive_context(self, query: str) -> str:
        """Get additional competitive context using tools"""
        context_parts = []
        
        # Use news tool for competitive intelligence
        if any(keyword in query.lower() for keyword in ['competitive', 'market', 'competitor', 'position']):
            news_result = self.tools['news'].func(f"{query} biotech competitor")
            context_parts.append(f"Recent Industry News:\n{news_result[:500]}...")
        
        # Use PubMed for competitive research
        if any(keyword in query.lower() for keyword in ['alternative', 'comparison', 'market']):
            pubmed_result = self.tools['pubmed'].func(f"{query} comparative effectiveness")
            context_parts.append(f"Comparative Research:\n{pubmed_result[:300]}...")
        
        return "\n\n".join(context_parts)