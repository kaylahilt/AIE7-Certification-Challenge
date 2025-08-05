"""
LangGraph Multi-Agent Orchestrator for Biotech Investment Research

Coordinates multiple specialized agents to provide comprehensive investment analysis.
Enhanced with LangSmith monitoring and tracing.
"""

from typing import Dict, List, Any, Optional
from langgraph.graph import StateGraph, END

from .financial_agent import FinancialAgent
from .clinical_agent import ClinicalAgent  
from .competitive_agent import CompetitiveAgent
from ..monitoring.langsmith_setup import trace_agent, log_workflow

# LangGraph expects dictionary-based state
from typing_extensions import TypedDict

class InvestmentResearchState(TypedDict):
    """State management for multi-agent research workflow"""
    query: str
    research_type: str  # comprehensive, financial, clinical, competitive
    agent_results: Dict[str, Any]
    synthesis: str
    confidence_scores: Dict[str, float]
    error_messages: List[str]
        
class BiotechResearchOrchestrator:
    """
    LangGraph-based orchestrator for multi-agent biotech investment research
    """
    
    def __init__(self, vector_store=None):
        """
        Initialize orchestrator with specialized agents
        
        Args:
            vector_store: Vector database for transcript search
        """
        self.vector_store = vector_store
        
        # Initialize specialized agents
        self.financial_agent = FinancialAgent(vector_store)
        self.clinical_agent = ClinicalAgent(vector_store)
        self.competitive_agent = CompetitiveAgent(vector_store)
        
        # Create LangGraph workflow
        self.workflow = self._create_workflow()
        
    def _create_workflow(self) -> StateGraph:
        """Create LangGraph workflow for multi-agent coordination"""
        
        workflow = StateGraph(InvestmentResearchState)
        
        # Add agent nodes
        workflow.add_node("financial_analysis", self._run_financial_agent)
        workflow.add_node("clinical_analysis", self._run_clinical_agent)
        workflow.add_node("competitive_analysis", self._run_competitive_agent)
        workflow.add_node("synthesize_results", self._synthesize_results)
        
        # Define workflow edges
        workflow.set_entry_point("financial_analysis")
        
        # Parallel execution of agents
        workflow.add_edge("financial_analysis", "clinical_analysis")
        workflow.add_edge("clinical_analysis", "competitive_analysis")  
        workflow.add_edge("competitive_analysis", "synthesize_results")
        workflow.add_edge("synthesize_results", END)
        
        return workflow.compile()
    
    def _run_financial_agent(self, state: InvestmentResearchState) -> InvestmentResearchState:
        """Execute financial agent analysis"""
        try:
            result = self.financial_agent.process_query(state["query"])
            state["agent_results"]["financial"] = result
            state["confidence_scores"]["financial"] = result.get("confidence", 0.0)
        except Exception as e:
            error_msg = f"Financial agent error: {str(e)}"
            state["error_messages"].append(error_msg)
            print(f"❌ {error_msg}")
            
        return state
    
    def _run_clinical_agent(self, state: InvestmentResearchState) -> InvestmentResearchState:
        """Execute clinical agent analysis"""
        try:
            result = self.clinical_agent.process_query(state["query"])
            state["agent_results"]["clinical"] = result
            state["confidence_scores"]["clinical"] = result.get("confidence", 0.0)
        except Exception as e:
            error_msg = f"Clinical agent error: {str(e)}"
            state["error_messages"].append(error_msg)
            print(f"❌ {error_msg}")
            
        return state
    
    def _run_competitive_agent(self, state: InvestmentResearchState) -> InvestmentResearchState:
        """Execute competitive agent analysis"""
        try:
            result = self.competitive_agent.process_query(state["query"])
            state["agent_results"]["competitive"] = result
            state["confidence_scores"]["competitive"] = result.get("confidence", 0.0)
        except Exception as e:
            error_msg = f"Competitive agent error: {str(e)}"
            state["error_messages"].append(error_msg)
            print(f"❌ {error_msg}")
            
        return state
    
    def _synthesize_results(self, state: InvestmentResearchState) -> InvestmentResearchState:
        """Synthesize results from all agents into comprehensive analysis"""
        try:
            synthesis_parts = []
            
            # Combine insights from all agents
            for agent_name, result in state["agent_results"].items():
                if result and result.get("analysis"):
                    confidence = state["confidence_scores"].get(agent_name, 0.0)
                    synthesis_parts.append(f"""
**{agent_name.title()} Analysis** (Confidence: {confidence:.2f})
{result['analysis']}
""")
            
            # Create overall synthesis
            if synthesis_parts:
                state["synthesis"] = f"""
# SRPT Investment Research Analysis

**Query:** {state["query"]}

{"".join(synthesis_parts)}

## Overall Assessment
- **Data Coverage:** {len([r for r in state["agent_results"].values() if r])} agents provided analysis
- **Average Confidence:** {sum(state["confidence_scores"].values()) / len(state["confidence_scores"]) if state["confidence_scores"] else 0:.2f}
- **Total Source Chunks:** {sum(r.get('source_chunks', 0) for r in state["agent_results"].values() if r)}

## Investment Implications
Based on the multi-agent analysis above, key investment considerations include both quantitative financial metrics and qualitative competitive positioning factors.
"""
            else:
                state["synthesis"] = f"❌ No analysis results available for query: {state['query']}"
                
        except Exception as e:
            error_msg = f"Synthesis error: {str(e)}"
            state["error_messages"].append(error_msg)
            state["synthesis"] = f"❌ Failed to synthesize results: {error_msg}"
            
        return state
    
    def research(self, query: str, research_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Conduct comprehensive investment research using multi-agent analysis
        
        Args:
            query: Investment research question
            research_type: Type of research (comprehensive, financial, clinical, competitive)
            
        Returns:
            Comprehensive research results
        """
        print(f"🚀 Starting multi-agent research: {query}")
        print(f"📊 Research type: {research_type}")
        
        # Initialize state
        initial_state: InvestmentResearchState = {
            "query": query,
            "research_type": research_type,
            "agent_results": {},
            "synthesis": "",
            "confidence_scores": {},
            "error_messages": []
        }
        
        # Execute workflow with LangSmith monitoring
        with trace_agent("orchestrator", query, {"research_type": research_type}) as tracer:
            try:
                final_state = self.workflow.invoke(initial_state)
                
                result = {
                    "query": query,
                    "research_type": research_type,
                    "agent_results": final_state["agent_results"],
                    "synthesis": final_state["synthesis"],
                    "confidence_scores": final_state["confidence_scores"],
                    "error_messages": final_state["error_messages"],
                    "success": len(final_state["error_messages"]) == 0
                }
                
                # Log the complete workflow to LangSmith
                log_workflow(result, query)
                
                return result
                
            except Exception as e:
                error_result = {
                    "query": query,
                    "research_type": research_type,
                    "agent_results": {},
                    "synthesis": f"❌ Orchestration failed: {str(e)}",
                    "confidence_scores": {},
                    "error_messages": [f"Orchestration error: {str(e)}"],
                    "success": False
                }
                
                # Log the error to LangSmith
                log_workflow(error_result, query)
                
                return error_result
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        return {
            "financial_agent": {
                "name": self.financial_agent.name,
                "description": self.financial_agent.description
            },
            "clinical_agent": {
                "name": self.clinical_agent.name,
                "description": self.clinical_agent.description
            },
            "competitive_agent": {
                "name": self.competitive_agent.name,
                "description": self.competitive_agent.description
            },
            "vector_store_connected": self.vector_store is not None
        }