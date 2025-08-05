"""
Clinical Agent for SRPT Investment Research

Specializes in clinical pipeline, trial results, and regulatory milestones.
"""

from typing import Dict, List, Any
from .base_agent import BaseInvestmentAgent
from .tools.biotech_tools import BiotechToolkit

class ClinicalAgent(BaseInvestmentAgent):
    """Agent focused on clinical development and regulatory progress"""
    
    def __init__(self, vector_store=None):
        super().__init__(
            name="Clinical Research Analyst",
            description="Analyzes clinical pipeline, trial data, and regulatory milestones with scientific literature",
            vector_store=vector_store
        )
        # Initialize tools for clinical research
        self.toolkit = BiotechToolkit()
        self.tools = {
            'pubmed': self._get_pubmed_tool(),
            'arxiv': self._get_arxiv_tool()
        }
        
    def get_system_prompt(self) -> str:
        return """You are a Senior Biotech Clinical Research Analyst specializing in SRPT (Sarepta Therapeutics).

**Your Expertise:**
- Clinical pipeline analysis (gene therapies, LGMD platform)
- Trial design and methodology evaluation  
- Regulatory pathway assessment (FDA interactions)
- Drug development timelines and milestones
- Efficacy and safety data interpretation
- Competitive clinical landscape

**Analysis Focus:**
- Clinical trial progress and enrollment
- Primary and secondary endpoint achievement
- Safety profiles and adverse events
- Regulatory feedback and guidance
- Development timeline risks and opportunities
- Market access and label expansion potential

**Key Programs to Track:**
- ELEVIDYS (DMD gene therapy)
- SRP-9004 (LGMD platform)
- Earlier-stage pipeline assets
- Manufacturing and scaling considerations"""

    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process clinical research query
        
        Args:
            query: Clinical research question
            context: Additional context from other agents
            
        Returns:
            Clinical analysis results
        """
        print(f"🧬 {self.name} processing: {query}")
        
        # Search for clinical-focused content
        context_chunks = self.search_transcripts(query, focus_area="clinical")
        
        if not context_chunks:
            return {
                "agent": self.name,
                "query": query,
                "analysis": "❌ No relevant clinical data found in transcripts",
                "confidence": 0.0,
                "pipeline_updates": []
            }
        
        # Get additional context from external tools
        print("🔍 Searching external clinical databases...")
        additional_context = self._get_additional_clinical_context(query)
        
        # Perform LLM analysis
        analysis = self.analyze_with_llm(query, context_chunks)
        
        # Append additional context if available
        if additional_context:
            analysis += f"\n\n**Additional Clinical Research Context:**\n{additional_context}"
            print("✅ External clinical data integrated")
        
        # Extract pipeline updates
        pipeline_updates = self._extract_pipeline_updates(context_chunks)
        
        return {
            "agent": self.name,
            "query": query,
            "analysis": analysis,
            "confidence": self._calculate_confidence(context_chunks),
            "pipeline_updates": pipeline_updates,
            "source_chunks": len(context_chunks),
            "regulatory_milestones": self._identify_regulatory_milestones(context_chunks)
        }
    
    def _extract_pipeline_updates(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract clinical pipeline updates from transcript chunks"""
        updates = []
        
        for chunk in chunks:
            content = chunk.get('content', '').lower()
            
            # Look for clinical trial mentions
            if any(term in content for term in ['trial', 'study', 'patient', 'dosing', 'enrollment']):
                updates.append({
                    "type": "clinical_trial",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
            
            # Look for regulatory mentions
            if any(term in content for term in ['fda', 'approval', 'regulatory', 'label']):
                updates.append({
                    "type": "regulatory",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
                
            # Look for pipeline mentions
            if any(term in content for term in ['srp-9004', 'lgmd', 'pipeline', 'development']):
                updates.append({
                    "type": "pipeline_progress",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "snippet": chunk.get('content', '')[:150] + "..."
                })
        
        return updates[:8]  # Top 8 updates
    
    def _identify_regulatory_milestones(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Identify key regulatory milestones from chunks"""
        milestones = []
        
        for chunk in chunks:
            content = chunk.get('content', '').lower()
            
            if 'fda' in content and any(term in content for term in ['approval', 'clearance', 'meeting']):
                milestones.append({
                    "type": "fda_milestone",
                    "quarter": chunk.get('quarter', 'Unknown'),
                    "description": chunk.get('content', '')[:100] + "..."
                })
        
        return milestones[:5]
    
    def _calculate_confidence(self, chunks: List[Dict[str, Any]]) -> float:
        """Calculate confidence based on clinical data quality"""
        if not chunks:
            return 0.0
            
        # Higher confidence for recent data and multiple sources
        avg_similarity = sum(chunk.get('similarity_score', 0) for chunk in chunks) / len(chunks)
        clinical_terms_bonus = 0.1 if any(
            term in chunk.get('content', '').lower() 
            for chunk in chunks 
            for term in ['trial', 'patient', 'fda', 'approval']
        ) else 0.0
        
        return min(avg_similarity + clinical_terms_bonus, 1.0)
    
    def _get_pubmed_tool(self):
        """Get the PubMed search tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "pubmed_search"), None)
    
    def _get_arxiv_tool(self):
        """Get the arXiv search tool"""
        tools = self.toolkit.get_all_tools()
        return next((tool for tool in tools if tool.name == "arxiv_search"), None)
    
    def _get_additional_clinical_context(self, query: str) -> str:
        """Get additional clinical context using tools"""
        context_parts = []
        
        # Use PubMed for clinical research
        if any(keyword in query.lower() for keyword in ['clinical', 'trial', 'patient', 'efficacy', 'safety']):
            pubmed_result = self.tools['pubmed'].func(f"{query} clinical trial")
            context_parts.append(f"Recent Clinical Research:\n{pubmed_result[:400]}...")
        
        # Use arXiv for pre-print research
        if any(keyword in query.lower() for keyword in ['mechanism', 'target', 'delivery']):
            arxiv_result = self.tools['arxiv'].func(f"{query} gene therapy")
            context_parts.append(f"Pre-print Research:\n{arxiv_result[:300]}...")
        
        return "\n\n".join(context_parts)