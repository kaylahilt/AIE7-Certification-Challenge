"""
Simplified LLM-based Topic Analysis

Uses LangChain for dynamic biotech topic classification only.
"""

from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from .transcript_models import (
    TopicAnalysisModel, BIOTECH_CATEGORIES, SpeakerChunkModel, QAExchangeModel
)


class TopicAnalyzer:
    """
    LangChain-based topic analyzer for biotech transcripts
    """
    
    def __init__(self, model: str = "gpt-3.5-turbo", temperature: float = 0.1):
        """
        Initialize the topic analyzer
        
        Args:
            model: OpenAI model to use
            temperature: Temperature for consistent classification
        """
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            max_tokens=500
        )
        
        # Setup topic analysis chain
        self._setup_topic_chain()
    
    def _setup_topic_chain(self):
        """Setup LangChain chain for topic analysis only"""
        
        # Dynamic topic analysis chain
        topic_prompt = ChatPromptTemplate.from_template("""
        Analyze this biotech transcript text and classify it into relevant categories:
        
        Text: "{text}"
        
        Available high-level categories:
        {categories}
        
        For the text provided:
        1. Identify the PRIMARY category that best fits the content
        2. List 2-4 SPECIFIC topics within that category (use snake_case format)
        3. Assign a relevance score (0.0 to 1.0) based on how clearly the text relates to biotech investment topics
        
        Examples of specific topics:
        - clinical: "phase_3_trial", "efficacy_data", "safety_profile", "patient_enrollment"
        - regulatory: "fda_approval", "pdufa_date", "regulatory_filing", "label_expansion"
        - commercial: "product_launch", "market_access", "pricing_strategy", "sales_performance"
        - financial: "revenue_guidance", "gross_margin", "cash_runway", "partnership_revenue"
        
        Be specific and investment-relevant in your topic identification.
        
        {format_instructions}
        """)
        
        topic_parser = JsonOutputParser(pydantic_object=TopicAnalysisModel)
        self.topic_chain = topic_prompt | self.llm | topic_parser
        
        # Intelligent speaker chunking chain
        speaker_prompt = ChatPromptTemplate.from_template("""
        Analyze this earnings call transcript section and intelligently chunk it by speaker.
        
        Text: "{text}"
        
        Your task:
        1. Identify the speaker's name and role (executive/analyst/operator)
        2. Break their content into natural, meaningful chunks
        3. Each chunk should be coherent and cover a single topic or idea
        4. Avoid breaking mid-sentence or mid-thought
        
        Guidelines:
        - Chunks should be 200-1500 characters for good retrieval
        - Each chunk should be self-contained and meaningful
        - Preserve important context within each chunk
        - Speaker names often appear as standalone lines or at start of paragraphs
        
        {format_instructions}
        """)
        
        speaker_parser = JsonOutputParser(pydantic_object=SpeakerChunkModel)
        self.speaker_chunk_chain = speaker_prompt | self.llm | speaker_parser
        
        # Q&A exchange extraction chain
        qa_prompt = ChatPromptTemplate.from_template("""
        Extract complete Q&A exchanges from this earnings call Q&A section.
        
        Text: "{text}"
        
        Your task:
        1. Identify complete question-answer pairs
        2. Include the analyst's name and firm if mentioned
        3. Keep the full context of each exchange
        4. Handle multi-part questions and answers
        
        Each exchange should include:
        - question: The analyst's complete question
        - answer: Management's complete answer
        - analyst: Analyst name and firm if available
        
        {format_instructions}
        """)
        
        qa_parser = JsonOutputParser(pydantic_object=QAExchangeModel)
        self.qa_extraction_chain = qa_prompt | self.llm | qa_parser
    
    def analyze_topic_dynamically(self, text: str) -> Dict[str, Any]:
        """
        Dynamically analyze topics using LLM with biotech categories
        """
        try:
            # Format categories for the prompt
            categories_text = "\n".join([
                f"- {cat}: {desc}" for cat, desc in BIOTECH_CATEGORIES.items()
            ])
            
            # Use LangChain chain for topic analysis
            topic_result = self.topic_chain.invoke({
                "text": text[:1000],  # Limit text length for efficiency
                "categories": categories_text,
                "format_instructions": JsonOutputParser(pydantic_object=TopicAnalysisModel).get_format_instructions()
            })
            
            return {
                'primary_category': topic_result['primary_category'],
                'specific_topics': topic_result['specific_topics'],
                'relevance_score': topic_result['relevance_score']
            }
            
        except Exception as e:
            print(f"⚠️  Topic analysis failed, using fallback: {str(e)}")
            return self._fallback_topic_analysis(text)
    
    def _fallback_topic_analysis(self, text: str) -> Dict[str, Any]:
        """Fallback topic analysis using keyword matching"""
        text_lower = text.lower()
        
        # Simple category detection
        category_scores = {}
        
        # Clinical keywords
        if any(word in text_lower for word in ['clinical', 'trial', 'patient', 'efficacy', 'safety']):
            category_scores['clinical'] = 0.7
            
        # Regulatory keywords  
        if any(word in text_lower for word in ['fda', 'regulatory', 'approval', 'filing']):
            category_scores['regulatory'] = 0.7
            
        # Commercial keywords
        if any(word in text_lower for word in ['launch', 'commercial', 'sales', 'market']):
            category_scores['commercial'] = 0.7
            
        # Financial keywords
        if any(word in text_lower for word in ['revenue', 'guidance', 'cash', 'margin', 'cost']):
            category_scores['financial'] = 0.8
            
        # Partnership keywords
        if any(word in text_lower for word in ['partnership', 'collaboration', 'deal']):
            category_scores['partnerships'] = 0.6
            
        # Competitive keywords
        if any(word in text_lower for word in ['competitive', 'competition', 'market share']):
            category_scores['competitive'] = 0.6
        
        # Operations keywords
        if any(word in text_lower for word in ['manufacturing', 'supply', 'operations']):
            category_scores['operations'] = 0.5
        
        # Get primary category
        if category_scores:
            primary_category = max(category_scores.keys(), key=lambda k: category_scores[k])
            relevance_score = category_scores[primary_category]
        else:
            primary_category = 'financial'  # Default fallback
            relevance_score = 0.3
        
        return {
            'primary_category': primary_category,
            'specific_topics': [f"{primary_category}_general"],
            'relevance_score': relevance_score
        }
    
    def chunk_speaker_content_intelligently(self, text: str) -> Dict[str, Any]:
        """
        Intelligently chunk speaker content using LLM reasoning
        """
        try:
            result = self.speaker_chunk_chain.invoke({
                "text": text[:3000],  # Limit for efficiency
                "format_instructions": JsonOutputParser(pydantic_object=SpeakerChunkModel).get_format_instructions()
            })
            
            return result
            
        except Exception as e:
            print(f"⚠️  Intelligent chunking failed: {str(e)}")
            # Fallback to simple paragraph splitting
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip() and len(p.strip()) > 100]
            
            return {
                'speaker_name': 'Unknown Speaker',
                'speaker_role': 'unknown',
                'content_chunks': paragraphs[:5]  # Limit chunks in fallback
            }
    
    def extract_qa_exchanges_intelligently(self, text: str) -> Dict[str, Any]:
        """
        Extract Q&A exchanges using LLM reasoning
        """
        try:
            result = self.qa_extraction_chain.invoke({
                "text": text[:4000],  # Limit for efficiency
                "format_instructions": JsonOutputParser(pydantic_object=QAExchangeModel).get_format_instructions()
            })
            
            return result
            
        except Exception as e:
            print(f"⚠️  Q&A extraction failed: {str(e)}")
            # Fallback: split by common patterns
            parts = text.split('Our next question comes from')
            exchanges = []
            
            for i, part in enumerate(parts):
                if i == 0 and len(part.strip()) > 200:
                    exchanges.append({
                        'question': 'Initial Q&A content',
                        'answer': part.strip()[:1000],
                        'analyst': 'Unknown'
                    })
                elif len(part.strip()) > 200:
                    exchanges.append({
                        'question': f'Question from part {i}',
                        'answer': part.strip()[:1000],
                        'analyst': 'Unknown Analyst'
                    })
            
            return {'exchanges': exchanges[:5]}  # Limit in fallback