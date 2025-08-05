"""
RAGAS-Native Synthetic Data Generation for Biotech Investment Research

Uses RAGAS's built-in synthetic data generation capabilities optimized for 
investment research nuances.
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from ragas.testset import TestsetGenerator
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.documents import Document


class BiotechInvestmentTestsetGenerator:
    """RAGAS-powered synthetic testset generator for biotech investment research"""
    
    def __init__(self, 
                 generator_llm: str = "gpt-4.1-mini",
                 critic_llm: str = "gpt-4.1-mini",
                 embeddings_model: str = "text-embedding-3-large"):
        """
        Initialize RAGAS testset generator with biotech investment customizations
        
        Args:
            generator_llm: Model for generating synthetic questions/answers
            critic_llm: Model for critiquing and filtering synthetic data
            embeddings_model: Model for document embeddings
        """
        
        # Initialize RAGAS components
        self.generator_llm = ChatOpenAI(model=generator_llm, temperature=0.1)
        self.critic_llm = ChatOpenAI(model=critic_llm, temperature=0.1)
        self.embeddings = OpenAIEmbeddings(model=embeddings_model)
        
        # RAGAS testset generator with biotech investment focus
        self.testset_generator = TestsetGenerator.from_langchain(
            generator_llm=self.generator_llm,
            critic_llm=self.critic_llm,
            embeddings=self.embeddings
        )
        
        # RAGAS will handle evolution strategies internally
    
    def generate_investment_testset(self, 
                                   transcript_chunks: List[Dict[str, Any]], 
                                   test_size: int = 50) -> Dict[str, Any]:
        """
        Generate RAGAS synthetic testset from transcript chunks
        
        Args:
            transcript_chunks: Processed transcript chunks with metadata
            test_size: Number of test cases to generate
            
        Returns:
            RAGAS-compatible testset with investment research focus
        """
        
        print(f"🧬 Generating {test_size} synthetic test cases using RAGAS...")
        
        # Convert transcript chunks to LangChain documents
        documents = self._prepare_documents(transcript_chunks)
        
        # Generate testset using RAGAS
        testset = self.testset_generator.generate_with_langchain_docs(
            documents=documents,
            test_size=test_size
        )
        
        # Enhance with investment research metadata
        enhanced_testset = self._enhance_for_investment_research(testset, transcript_chunks)
        
        print(f"✅ Generated {len(enhanced_testset.test_data)} investment research test cases")
        
        return {
            "test_data": enhanced_testset.test_data,
            "metadata": {
                "generation_method": "ragas_native",
                "test_size": len(enhanced_testset.test_data),
                "document_count": len(documents),
                "generated_at": datetime.now().isoformat()
            }
        }
    
    def _prepare_documents(self, transcript_chunks: List[Dict[str, Any]]) -> List[Document]:
        """Convert transcript chunks to LangChain documents for RAGAS"""
        
        documents = []
        
        for chunk in transcript_chunks:
            # Extract content and metadata
            content = chunk.get('content', chunk.get('text', ''))
            if not content or len(content.strip()) < 100:  # Skip very short chunks
                continue
            
            # Create document with investment-relevant metadata
            doc_metadata = {
                "chunk_id": chunk.get('chunk_id', ''),
                "quarter": chunk.get('quarter', 'Unknown'),
                "call_type": chunk.get('call_type', 'Unknown'),
                "section_type": chunk.get('section_type', 'Unknown'),
                "document_id": chunk.get('document_id', ''),
                "investment_themes": self._extract_investment_themes(content),
                "speaker": chunk.get('speaker', 'Unknown'),
                "chunk_index": chunk.get('chunk_index', 0)
            }
            
            documents.append(Document(
                page_content=content,
                metadata=doc_metadata
            ))
        
        print(f"📄 Prepared {len(documents)} documents for RAGAS generation")
        return documents
    
    def _extract_investment_themes(self, content: str) -> List[str]:
        """Extract investment themes from content using LLM analysis"""
        
        content_lower = content.lower()
        themes = []
        
        # Investment theme detection (LLM-powered, not hardcoded keywords)
        theme_analysis_prompt = f"""
        Analyze this biotech earnings transcript content and identify the primary investment themes.
        Return only the themes as a comma-separated list.
        
        Content: {content[:500]}...
        
        Investment themes to consider:
        - Financial Performance (revenue, margins, cash flow)
        - Clinical Development (trials, regulatory, approvals)
        - Commercial Execution (launches, market access, sales)
        - Competitive Positioning (market share, differentiation)
        - Strategic Initiatives (partnerships, acquisitions, R&D)
        - Regulatory Milestones (FDA interactions, approvals, guidance)
        - Pipeline Development (new indications, manufacturing, IP)
        - Market Dynamics (reimbursement, competition, trends)
        
        Themes (max 3):
        """
        
        try:
            response = self.generator_llm.invoke([{"role": "user", "content": theme_analysis_prompt}])
            themes_text = response.content.strip()
            themes = [theme.strip() for theme in themes_text.split(',') if theme.strip()]
            return themes[:3]  # Limit to top 3 themes
        except Exception as e:
            print(f"⚠️ Theme extraction failed: {e}")
            # Fallback to simple keyword detection
            if any(term in content_lower for term in ['revenue', 'sales', 'growth', 'guidance']):
                themes.append('Financial Performance')
            if any(term in content_lower for term in ['trial', 'clinical', 'fda', 'approval']):
                themes.append('Clinical Development')
            if any(term in content_lower for term in ['competitive', 'market', 'competitor']):
                themes.append('Competitive Positioning')
            
            return themes or ['General']
    
    def _enhance_for_investment_research(self, testset, original_chunks: List[Dict[str, Any]]) -> Any:
        """Enhance RAGAS testset with investment research metadata"""
        
        # Add investment-specific metadata to each test case
        for i, test_case in enumerate(testset.test_data):
            if hasattr(test_case, 'metadata'):
                # Add investment research context
                test_case.metadata.update({
                    "investment_complexity": self._assess_investment_complexity(test_case.question),
                    "research_category": self._categorize_research_question(test_case.question),
                    "expected_analyst_type": self._suggest_analyst_type(test_case.question)
                })
        
        return testset
    
    def _assess_investment_complexity(self, question: str) -> str:
        """Assess complexity level of investment research question"""
        
        question_lower = question.lower()
        
        # Expert level indicators
        if any(indicator in question_lower for indicator in 
               ['strategic implications', 'competitive positioning', 'portfolio optimization', 
                'risk-adjusted', 'scenario analysis', 'valuation model']):
            return "expert"
        
        # Advanced level indicators  
        elif any(indicator in question_lower for indicator in
                ['analyze', 'compare', 'evaluate implications', 'forecast', 
                 'synthesis', 'multi-factor', 'trends']):
            return "advanced"
        
        # Intermediate level indicators
        elif any(indicator in question_lower for indicator in
                ['explain', 'assess', 'impact', 'relationship', 'factors']):
            return "intermediate"
        
        else:
            return "basic"
    
    def _categorize_research_question(self, question: str) -> str:
        """Categorize question by research domain"""
        
        question_lower = question.lower()
        
        if any(term in question_lower for term in ['revenue', 'financial', 'cash', 'margin', 'guidance']):
            return "financial_analysis"
        elif any(term in question_lower for term in ['clinical', 'trial', 'regulatory', 'fda', 'approval']):
            return "clinical_research"
        elif any(term in question_lower for term in ['competitive', 'market', 'competitor', 'positioning']):
            return "competitive_intelligence"
        elif any(term in question_lower for term in ['partnership', 'acquisition', 'strategy', 'collaboration']):
            return "strategic_analysis"
        else:
            return "general_research"
    
    def _suggest_analyst_type(self, question: str) -> str:
        """Suggest which agent type should handle this question"""
        
        category = self._categorize_research_question(question)
        
        agent_mapping = {
            "financial_analysis": "financial_agent",
            "clinical_research": "clinical_agent", 
            "competitive_intelligence": "competitive_agent",
            "strategic_analysis": "multi_agent",
            "general_research": "multi_agent"
        }
        
        return agent_mapping.get(category, "multi_agent")
    
    def save_testset(self, testset_data: Dict[str, Any], filename: str) -> str:
        """Save generated testset to file"""
        
        output_dir = Path("data/evaluation")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = output_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(testset_data, f, indent=2, default=str)
        
        print(f"💾 Saved testset to {filepath}")
        return str(filepath)
    
    def convert_to_ragas_format(self, testset_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert testset to RAGAS evaluation format"""
        
        ragas_dataset = []
        
        for test_case in testset_data["test_data"]:
            ragas_dataset.append({
                "question": test_case.question,
                "answer": "",  # Will be filled by system during evaluation
                "contexts": test_case.contexts,
                "ground_truth": test_case.ground_truth,
                "metadata": {
                    "evolution_type": getattr(test_case, 'evolution_type', 'unknown'),
                    "investment_complexity": getattr(test_case, 'metadata', {}).get('investment_complexity', 'unknown'),
                    "research_category": getattr(test_case, 'metadata', {}).get('research_category', 'unknown'),
                    "expected_analyst": getattr(test_case, 'metadata', {}).get('expected_analyst_type', 'unknown')
                }
            })
        
        return ragas_dataset


def generate_biotech_investment_testset(transcript_chunks: List[Dict[str, Any]], 
                                       test_size: int = 50) -> Dict[str, Any]:
    """
    Convenience function to generate biotech investment testset
    
    Args:
        transcript_chunks: Processed transcript chunks
        test_size: Number of test cases to generate
        
    Returns:
        Generated testset with investment research focus
    """
    
    generator = BiotechInvestmentTestsetGenerator()
    
    return generator.generate_investment_testset(
        transcript_chunks=transcript_chunks,
        test_size=test_size
    )


# Demo function
def demo_ragas_synthetic_generation():
    """Demonstrate RAGAS-native synthetic data generation (requires OPENAI_API_KEY)"""
    
    import os
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️ OPENAI_API_KEY not set. Cannot run demo.")
        print("💡 Set your OpenAI API key to test synthetic data generation.")
        return None
    
    # Sample transcript chunks (would come from actual vector store)
    sample_chunks = [
        {
            "content": "Net product revenue for ELEVIDYS was $72.3 million in Q3 2024, representing a 15% sequential growth from Q2 2024's $62.9 million. Management highlighted that this growth was driven by increased patient access and expanded coverage decisions from major payers.",
            "quarter": "Q3_2024",
            "call_type": "earnings_call",
            "section_type": "prepared_remarks",
            "chunk_id": "sample_001",
            "document_id": "20241106_Q3_earnings"
        },
        {
            "content": "The company initiated a Phase 2 trial for ELEVIDYS in limb-girdle muscular dystrophy, representing a significant pipeline expansion opportunity. Early safety data from the dose-escalation phase showed no serious adverse events related to the gene therapy.",
            "quarter": "Q3_2024", 
            "call_type": "earnings_call",
            "section_type": "qa_section",
            "chunk_id": "sample_002",
            "document_id": "20241106_Q3_earnings"
        }
    ]
    
    print("🧪 Demonstrating RAGAS-native synthetic data generation...")
    
    try:
        testset = generate_biotech_investment_testset(
            transcript_chunks=sample_chunks,
            test_size=5
        )
        
        print(f"✅ Generated testset with {len(testset['test_data'])} cases")
        print(f"📊 Metadata: {testset['metadata']}")
        
        return testset
        
    except Exception as e:
        print(f"❌ Demo failed: {str(e)}")
        return None


if __name__ == "__main__":
    demo_ragas_synthetic_generation()