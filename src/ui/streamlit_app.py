"""
SRPT Investment Research Interface

Streamlit-based interface for comprehensive biotech investment research.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import our system components
from src.agents.orchestrator import BiotechResearchOrchestrator
from src.schemas.core.transcript.vector_store import create_vector_store
# Polygon integration removed as requested

class BiotechResearchApp:
    """Main Streamlit application for biotech investment research"""
    
    def __init__(self):
        """Initialize the research application"""
        self.setup_page_config()
        self.initialize_session_state()
        
    def setup_page_config(self):
        """Configure Streamlit page settings"""
        st.set_page_config(
            page_title="Biotech Investment Research Agent",
            page_icon="🧬",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'vector_store' not in st.session_state:
            st.session_state.vector_store = None
        if 'orchestrator' not in st.session_state:
            st.session_state.orchestrator = None
        if 'polygon_agent' not in st.session_state:
            st.session_state.polygon_agent = None
        if 'research_history' not in st.session_state:
            st.session_state.research_history = []
    
    def run(self):
        """Main application entry point"""
        self.render_header()
        self.render_sidebar()
        self.render_main_content()
        
    def render_header(self):
        """Render application header"""
        st.title("🧬 Biotech Investment Research Agent")
        st.markdown("""
        **AI-Powered Biotech Investment Analysis** | *Multi-Company Research Platform*
        
        Comprehensive multi-agent research system analyzing earnings transcripts, clinical data, and market intelligence.
        """)
        
        # System status indicators
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.session_state.vector_store:
                stats = st.session_state.vector_store.get_collection_stats()
                vector_count = stats.get('total_points', 0)
                st.metric("📊 Vector Database", f"{vector_count} chunks", "✅ Connected")
            else:
                st.metric("📊 Vector Database", "Not loaded", "❌ Disconnected")
        
        with col2:
            if st.session_state.orchestrator:
                st.metric("🤖 Multi-Agent System", "3 agents", "✅ Ready")
            else:
                st.metric("🤖 Multi-Agent System", "Not loaded", "❌ Not Ready")
        
        with col3:
            st.metric("📈 Transcript Coverage", "12 quarters", "Q2'24 - Q1'25")
            
        with col4:
            st.metric("🔍 Research Sessions", len(st.session_state.research_history))
    
    def render_sidebar(self):
        """Render sidebar with system controls and settings"""
        with st.sidebar:
            st.header("🔧 System Controls")
            
            # Initialize system components
            if st.button("🚀 Initialize Research System", use_container_width=True):
                self.initialize_system()
            
            st.divider()
            
            # Research settings
            st.header("⚙️ Research Settings")
            
            research_type = st.selectbox(
                "Analysis Type",
                ["Comprehensive", "Financial Focus", "Clinical Focus", "Competitive Focus"],
                help="Select the type of analysis to perform"
            )
            
            enable_polygon = st.checkbox(
                "🔴 Enable Real-Time Data",
                help="Include current market data (requires Polygon API key)"
            )
            
            confidence_threshold = st.slider(
                "Confidence Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.6,
                step=0.1,
                help="Minimum confidence score for results"
            )
            
            st.divider()
            
            # Research history
            st.header("📚 Research History")
            if st.session_state.research_history:
                for i, research in enumerate(st.session_state.research_history[-5:], 1):
                    timestamp = research.get('timestamp', 'Unknown')
                    query = research.get('query', 'Unknown')[:50] + "..."
                    if st.button(f"{i}. {timestamp[:10]} - {query}", key=f"history_{i}"):
                        self.display_historical_research(research)
            else:
                st.info("No research sessions yet")
            
            if st.button("🗑️ Clear History"):
                st.session_state.research_history = []
                st.rerun()
    
    def initialize_system(self):
        """Initialize the research system components"""
        with st.spinner("🔄 Initializing research system..."):
            try:
                # Check for required API keys
                if not os.getenv("OPENAI_API_KEY"):
                    st.error("❌ OPENAI_API_KEY not found in environment variables")
                    return
                
                # Initialize vector store
                with st.spinner("📊 Connecting to vector database..."):
                    st.session_state.vector_store = create_vector_store(collection_name="srpt_all_transcripts")
                    stats = st.session_state.vector_store.get_collection_stats()
                    st.info(f"📊 Connected to vector store with {stats.get('total_points', 0)} chunks")
                
                # Initialize orchestrator
                with st.spinner("🤖 Initializing multi-agent system..."):
                    st.session_state.orchestrator = BiotechResearchOrchestrator(
                        vector_store=st.session_state.vector_store
                    )
                    st.info("🤖 Multi-agent orchestrator ready")
                
                st.success("✅ Research system initialized successfully!")
                st.balloons()
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Failed to initialize system: {str(e)}")
                st.exception(e)
    
    def render_main_content(self):
        """Render main content area"""
        if not st.session_state.orchestrator:
            self.render_welcome_screen()
        else:
            self.render_research_interface()
    
    def render_welcome_screen(self):
        """Render welcome screen when system is not initialized"""
        st.info("👈 Please initialize the research system using the sidebar to begin.")
        
        # System overview
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Research Capabilities")
            st.markdown("""
            - **Multi-Agent Analysis**: Financial, Clinical, and Competitive intelligence
            - **350+ Transcript Chunks**: Comprehensive SRPT earnings data
            - **12 Quarter Coverage**: Q2 2024 through Q1 2025 
            - **Semantic Search**: AI-powered content discovery
            - **Real-Time Integration**: Current market data via Polygon API
            - **RAGAS Evaluation**: Quality-assured AI responses
            """)
        
        with col2:
            st.subheader("📊 System Architecture")
            st.markdown("""
            - **Vector Database**: Qdrant with OpenAI embeddings
            - **LLM Integration**: GPT-4 for analysis and synthesis
            - **LangGraph Orchestration**: Multi-agent workflow management
            - **Intelligent Chunking**: 300-800 character optimized segments
            - **Topic Classification**: Biotech investment categories
            - **Export Capabilities**: Research report generation
            """)
    
    def render_research_interface(self):
        """Render main research interface"""
        st.subheader("💡 Investment Research Query")
        
        # Query input section
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_area(
                "Enter your investment research question:",
                placeholder="e.g., What was ELEVIDYS revenue performance in Q4 2024 and how does it compare to guidance?",
                help="Ask specific questions about biotech financial performance, clinical pipeline, or competitive positioning",
                key="main_query"
            )
        
        with col2:
            research_type_map = {
                "Comprehensive": "comprehensive",
                "Financial Focus": "financial", 
                "Clinical Focus": "clinical",
                "Competitive Focus": "competitive"
            }
            research_type = research_type_map.get(st.selectbox("Analysis Type", list(research_type_map.keys())), "comprehensive")
            
            run_analysis = st.button("🔍 Run Analysis", use_container_width=True, type="primary")
        
        # Query suggestions
        st.subheader("💭 Sample Research Questions")
        suggestions = [
            "What was ELEVIDYS revenue performance in Q4 2024?",
            "What are the key clinical pipeline updates for LGMD programs?", 
            "How is the company positioned competitively in gene therapy?",
            "What is the cash flow and profitability outlook?",
            "What regulatory milestones are expected in 2025?"
        ]
        
        cols = st.columns(len(suggestions))
        suggestion_clicked = None
        for i, suggestion in enumerate(suggestions):
            with cols[i]:
                if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                    suggestion_clicked = suggestion
        
        # Execute research if button clicked or suggestion selected
        if run_analysis and query.strip():
            self.execute_research(query, research_type)
        elif run_analysis and not query.strip():
            st.warning("Please enter a research question")
        elif suggestion_clicked:
            self.execute_research(suggestion_clicked, "comprehensive")
        
        # Display results below the query interface
        if st.session_state.research_history:
            st.divider()
            self.display_latest_results()
    
    def execute_research(self, query: str, research_type: str):
        """Execute research query and store results"""
        # Create status placeholders
        status_container = st.container()
        
        with status_container:
            st.subheader("🔄 Agent Processing Status")
            
            # Create status columns for each agent
            col1, col2, col3 = st.columns(3)
            
            with col1:
                financial_status = st.empty()
                financial_status.info("💰 **Financial Agent**: Initializing...")
            
            with col2:
                clinical_status = st.empty()
                clinical_status.info("🧬 **Clinical Agent**: Waiting...")
                
            with col3:
                competitive_status = st.empty()
                competitive_status.info("⚔️ **Competitive Agent**: Waiting...")
        
        try:
            # Update status - Financial Agent
            financial_status.info("💰 **Financial Agent**: Searching transcripts...")
            
            # Check if this is financial-focused or comprehensive
            if research_type in ["financial", "comprehensive"]:
                financial_status.warning("💰 **Financial Agent**: 🔍 Searching financial news and market data...")
            
            # Update status - Clinical Agent  
            clinical_status.info("🧬 **Clinical Agent**: Searching transcripts...")
            
            # Check if this is clinical-focused or comprehensive
            if research_type in ["clinical", "comprehensive"]:
                clinical_status.warning("🧬 **Clinical Agent**: 🔍 Searching external clinical databases...")
            
            # Update status - Competitive Agent
            competitive_status.info("⚔️ **Competitive Agent**: Searching transcripts...")
            
            # Check if this is competitive-focused or comprehensive  
            if research_type in ["competitive", "comprehensive"]:
                competitive_status.warning("⚔️ **Competitive Agent**: 🔍 Searching competitive intelligence sources...")
            
            # Execute research
            results = st.session_state.orchestrator.research(query, research_type)
            
            # Update final status
            financial_status.success("💰 **Financial Agent**: ✅ Analysis complete")
            clinical_status.success("🧬 **Clinical Agent**: ✅ Analysis complete") 
            competitive_status.success("⚔️ **Competitive Agent**: ✅ Analysis complete")
            
            # Add to history
            research_session = {
                "timestamp": datetime.now().isoformat(),
                "query": query,
                "research_type": research_type,
                "results": results
            }
            st.session_state.research_history.append(research_session)
            
            # Rerun to display results below
            st.rerun()
            
        except Exception as e:
            # Update status to show error
            financial_status.error("💰 **Financial Agent**: ❌ Error occurred")
            clinical_status.error("🧬 **Clinical Agent**: ❌ Error occurred") 
            competitive_status.error("⚔️ **Competitive Agent**: ❌ Error occurred")
            st.error(f"❌ Research failed: {str(e)}")
    
    def display_latest_results(self):
        """Display the most recent research results below the query interface"""
        if not st.session_state.research_history:
            return
            
        latest_session = st.session_state.research_history[-1]
        results = latest_session["results"]
        query = latest_session["query"]
        research_type = latest_session["research_type"]
        
        st.subheader("🔬 Research Results")
        st.info(f"**Query:** {query}")
        st.caption(f"Analysis Type: {research_type.title()} | Timestamp: {latest_session['timestamp'][:19]}")
        
        # Display the comprehensive results
        self.display_research_results(results)
    
    def display_research_results(self, results: Dict[str, Any]):
        """Display comprehensive research results"""
        confidence_scores = results.get("confidence_scores", {})
        agent_results = results.get("agent_results", {})
        synthesis = results.get("synthesis", "No synthesis available")
        
        # Overall Assessment at the top
        st.subheader("🎯 Overall Assessment")
        
        # Generate cohesive consolidated summary
        consolidated_summary = self._generate_consolidated_summary(agent_results, confidence_scores)
        st.markdown(consolidated_summary)
        
        # Quick metrics overview
        st.subheader("📊 Analysis Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_confidence = sum(confidence_scores.values()) / len(confidence_scores) if confidence_scores else 0
            st.metric("🎯 Avg Confidence", f"{avg_confidence:.2f}", 
                     help="Average confidence across all agents (0.0-1.0). Higher = more reliable data found")
        
        with col2:
            total_chunks = sum(r.get('source_chunks', 0) for r in agent_results.values() if r)
            st.metric("📚 Sources", total_chunks, 
                     help="Total transcript chunks analyzed across all agents")
        
        with col3:
            active_agents = len([r for r in agent_results.values() if r and r.get('analysis')])
            st.metric("🤖 Active Agents", f"{active_agents}/3",
                     help="Number of agents that found relevant data")
        
        with col4:
            success_rate = "✅" if results.get("success", True) else "❌"
            st.metric("📈 Status", success_rate)
        
        # Main synthesis
        st.subheader("💡 Detailed Investment Analysis")
        st.markdown(synthesis)
        
        # Confidence visualization
        if confidence_scores:
            st.subheader("📈 Agent Confidence Breakdown")
            fig = px.bar(
                x=list(confidence_scores.keys()),
                y=list(confidence_scores.values()),
                title="Data Quality Score by Agent",
                labels={'x': 'Agent', 'y': 'Confidence Score (0.0-1.0)'},
                color=list(confidence_scores.values()),
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(height=250, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
            st.caption("**Confidence Score Meaning:** Measures data quality and relevance found by each agent. Higher scores indicate more relevant, recent, and comprehensive data was available for analysis.")
        
        # Individual agent results
        st.subheader("🔍 Individual Agent Analyses")
        
        for agent_name, agent_result in agent_results.items():
            if agent_result and agent_result.get("analysis"):
                with st.expander(f"💼 {agent_name.title()} Analysis (Confidence: {confidence_scores.get(agent_name, 0):.3f})"):
                    st.markdown(agent_result["analysis"])
                    
                    # Show key metrics if available
                    if agent_name == "financial" and "key_metrics" in agent_result:
                        st.subheader("📊 Key Financial Metrics")
                        metrics_df = pd.DataFrame(agent_result["key_metrics"])
                        if not metrics_df.empty:
                            st.dataframe(metrics_df, use_container_width=True)
                    
                    elif agent_name == "clinical" and "pipeline_updates" in agent_result:
                        st.subheader("🧬 Pipeline Updates")
                        updates_df = pd.DataFrame(agent_result["pipeline_updates"])
                        if not updates_df.empty:
                            st.dataframe(updates_df, use_container_width=True)
                    
                    elif agent_name == "competitive" and "competitive_insights" in agent_result:
                        st.subheader("⚔️ Competitive Insights")
                        insights_df = pd.DataFrame(agent_result["competitive_insights"])
                        if not insights_df.empty:
                            st.dataframe(insights_df, use_container_width=True)
        
        # Export options
        st.subheader("📤 Export Options")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Download Report (JSON)", use_container_width=True):
                self.download_json_report(results)
        
        with col2:
            if st.button("📊 Download Summary (CSV)", use_container_width=True):
                self.download_csv_summary(results)
        
        with col3:
            if st.button("📋 Copy to Clipboard", use_container_width=True):
                st.code(synthesis, language="markdown")
    
    def download_json_report(self, results: Dict[str, Any]):
        """Generate JSON report download"""
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "query": results.get("query", ""),
            "research_type": results.get("research_type", ""),
            "results": results
        }
        
        st.download_button(
            label="📥 Download Full Report",
            data=json.dumps(report_data, indent=2),
            file_name=f"srpt_research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    def download_csv_summary(self, results: Dict[str, Any]):
        """Generate CSV summary download"""
        summary_data = []
        
        for agent_name, agent_result in results.get("agent_results", {}).items():
            if agent_result:
                summary_data.append({
                    "Agent": agent_name.title(),
                    "Confidence": results.get("confidence_scores", {}).get(agent_name, 0),
                    "Source_Chunks": agent_result.get("source_chunks", 0),
                    "Analysis_Available": bool(agent_result.get("analysis"))
                })
        
        if summary_data:
            df = pd.DataFrame(summary_data)
            csv = df.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Summary",
                data=csv,
                file_name=f"srpt_analysis_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    def _extract_agent_summaries(self, agent_results: Dict[str, Any]) -> Dict[str, str]:
        """Extract concise summaries from each agent's analysis"""
        summaries = {}
        
        for agent_name, agent_result in agent_results.items():
            if not agent_result or not agent_result.get("analysis"):
                summaries[agent_name] = "No relevant data found for this query."
                continue
            
            analysis = agent_result["analysis"]
            
            # Extract first meaningful sentences as summary
            sentences = analysis.replace('\n', ' ').split('.')
            summary_sentences = []
            
            for sentence in sentences[:5]:  # Look at first 5 sentences
                sentence = sentence.strip()
                if len(sentence) > 20 and not sentence.startswith('#'):
                    summary_sentences.append(sentence)
                    if len(' '.join(summary_sentences)) > 150:  # Limit length
                        break
            
            summary = '. '.join(summary_sentences) + '.' if summary_sentences else "Analysis completed but no key findings extracted."
            
            # Truncate if too long
            if len(summary) > 200:
                summary = summary[:200] + "..."
            
            summaries[agent_name] = summary
        
        return summaries
    
    def _generate_consolidated_summary(self, agent_results: Dict[str, Any], confidence_scores: Dict[str, float]) -> str:
        """Generate a cohesive consolidated summary across all agents"""
        
        # Extract key findings from each agent
        agent_findings = {}
        
        for agent_name, agent_result in agent_results.items():
            if not agent_result or not agent_result.get("analysis"):
                continue
                
            analysis = agent_result["analysis"]
            
            # Extract key facts and insights
            if "**📊 TRANSCRIPT FACTS:**" in analysis:
                # Extract facts section
                facts_start = analysis.find("**📊 TRANSCRIPT FACTS:**")
                facts_end = analysis.find("**🔍 INVESTMENT ANALYSIS:**")
                if facts_end == -1:
                    facts_end = analysis.find("**📋 SOURCE SUMMARY:**")
                if facts_end == -1:
                    facts_end = len(analysis)
                
                facts_section = analysis[facts_start:facts_end].replace("**📊 TRANSCRIPT FACTS:**", "").strip()
                
                # Get investment analysis section too
                if "**🔍 INVESTMENT ANALYSIS:**" in analysis:
                    analysis_start = analysis.find("**🔍 INVESTMENT ANALYSIS:**")
                    analysis_end = analysis.find("**📋 SOURCE SUMMARY:")
                    if analysis_end == -1:
                        analysis_end = analysis.find("**⚠️ LIMITATIONS:")
                    if analysis_end == -1:
                        analysis_end = len(analysis)
                    
                    analysis_section = analysis[analysis_start:analysis_end].replace("**🔍 INVESTMENT ANALYSIS:**", "").strip()
                    combined_content = facts_section + " " + analysis_section
                else:
                    combined_content = facts_section
            else:
                # Fallback: use full analysis
                combined_content = analysis
            
            # Extract most important sentences
            sentences = combined_content.replace('\n', ' ').split('.')
            important_sentences = []
            
            for sentence in sentences:
                sentence = sentence.strip()
                # Look for sentences with key financial/clinical/competitive terms
                if len(sentence) > 40 and not sentence.startswith('#') and not sentence.startswith('**'):
                    # Prioritize sentences with key investment terms
                    key_terms = ['revenue', 'earnings', 'growth', 'clinical', 'trial', 'FDA', 'approval', 
                                'competitive', 'market', 'guidance', 'pipeline', 'safety', 'efficacy']
                    if any(term in sentence.lower() for term in key_terms):
                        important_sentences.append(sentence)
                        if len(important_sentences) >= 2:
                            break
            
            if not important_sentences:
                # Fallback to first meaningful sentences
                for sentence in sentences[:3]:
                    sentence = sentence.strip()
                    if len(sentence) > 30 and not sentence.startswith('#') and not sentence.startswith('**'):
                        important_sentences.append(sentence)
                        if len(important_sentences) >= 1:
                            break
            
            agent_findings[agent_name] = important_sentences
        
        # Synthesize into coherent paragraph
        if not any(agent_findings.values()):
            return "**📋 Summary:** No significant findings were identified across the analyzed data sources."
        
        # Build narrative summary
        summary_sentences = []
        
        # Start with financial context if available
        if agent_findings.get("financial"):
            financial_sentence = agent_findings["financial"][0]
            summary_sentences.append(financial_sentence)
        
        # Add clinical insights
        if agent_findings.get("clinical"):
            clinical_sentence = agent_findings["clinical"][0]
            # Connect to previous sentence
            if summary_sentences:
                summary_sentences.append(f"From a clinical perspective, {clinical_sentence.lower()}")
            else:
                summary_sentences.append(clinical_sentence)
        
        # Add competitive context
        if agent_findings.get("competitive"):
            competitive_sentence = agent_findings["competitive"][0]
            # Connect to previous sentences
            if summary_sentences:
                summary_sentences.append(f"Competitively, {competitive_sentence.lower()}")
            else:
                summary_sentences.append(competitive_sentence)
        
        # Add additional insights if we have room (aim for 3-5 sentences)
        if len(summary_sentences) < 4:
            for agent_name, findings in agent_findings.items():
                if len(findings) > 1 and len(summary_sentences) < 5:
                    summary_sentences.append(findings[1])
        
        # Add confidence assessment
        avg_confidence = sum(confidence_scores.values()) / len(confidence_scores) if confidence_scores else 0
        confidence_text = "high" if avg_confidence > 0.7 else "moderate" if avg_confidence > 0.5 else "limited"
        
        if len(summary_sentences) < 5:
            summary_sentences.append(f"This analysis is based on {confidence_text} confidence data from available transcript sources.")
        
        # Join into coherent paragraph
        paragraph = " ".join(summary_sentences)
        
        # Clean up any formatting issues
        paragraph = paragraph.replace("  ", " ").replace(" .", ".").strip()
        
        return paragraph
    
    def _calculate_risk_likelihood(self, synthesis: str, agent_results: Dict[str, Any]) -> float:
        """Calculate risk likelihood for risk-based queries"""
        
        # Check if this is a risk-related query
        risk_keywords = ['risk', 'pulled', 'withdrawn', 'safety', 'concern', 'problem', 'issue', 'failure']
        if not any(keyword in synthesis.lower() for keyword in risk_keywords):
            return None
        
        # Analyze the synthesis and agent results for risk indicators
        risk_score = 0.0
        factors = 0
        
        # Check synthesis for risk language
        high_risk_phrases = ['high risk', 'significant risk', 'major concern', 'likely', 'probable', 'serious']
        moderate_risk_phrases = ['moderate risk', 'some risk', 'possible', 'potential concern', 'monitoring']
        low_risk_phrases = ['low risk', 'minimal risk', 'unlikely', 'rare', 'well-managed', 'no evidence']
        
        synthesis_lower = synthesis.lower()
        
        if any(phrase in synthesis_lower for phrase in high_risk_phrases):
            risk_score += 0.8
            factors += 1
        elif any(phrase in synthesis_lower for phrase in moderate_risk_phrases):
            risk_score += 0.5
            factors += 1
        elif any(phrase in synthesis_lower for phrase in low_risk_phrases):
            risk_score += 0.2
            factors += 1
        
        # Check agent confidence - lower confidence might indicate uncertainty/risk
        confidence_scores = [r.get('confidence', 0) for r in agent_results.values() if r]
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            # Lower confidence suggests more uncertainty, potentially higher risk
            uncertainty_factor = 1.0 - avg_confidence
            risk_score += uncertainty_factor * 0.3
            factors += 1
        
        # Check for specific safety mentions
        if 'safety' in synthesis_lower or 'adverse' in synthesis_lower:
            risk_score += 0.3
            factors += 1
        
        # Default moderate risk if we can't determine clearly
        if factors == 0:
            return 0.5
        
        # Average the risk factors and ensure it's between 0 and 1
        final_risk = risk_score / factors if factors > 0 else 0.5
        return min(max(final_risk, 0.0), 1.0)
    
    def display_historical_research(self, research: Dict[str, Any]):
        """Display historical research session"""
        st.subheader(f"📚 Historical Research: {research['timestamp'][:19]}")
        st.markdown(f"**Query:** {research['query']}")
        st.markdown(f"**Type:** {research['research_type']}")
        
        # Show results
        self.display_research_results(research['results'])

def main():
    """Main application entry point"""
    try:
        # Load environment variables
        from dotenv import load_dotenv
        load_dotenv()
        
        # Initialize and run app
        app = BiotechResearchApp()
        app.run()
        
    except Exception as e:
        st.error(f"❌ Application error: {str(e)}")
        st.info("Please ensure all dependencies are installed and environment variables are configured.")

if __name__ == "__main__":
    main()