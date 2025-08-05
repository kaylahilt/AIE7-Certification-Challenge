"""
Synthetic Data Generator for RAGAS Evaluation

Generates high-quality Q&A pairs from SRPT transcript chunks for evaluation.
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import random

class InvestmentQAGenerator:
    """
    Generates synthetic Q&A pairs focused on biotech investment themes
    """
    
    def __init__(self, llm_model: str = "gpt-4.1-mini"):
        """
        Initialize Q&A generator
        
        Args:
            llm_model: OpenAI model for Q&A generation
        """
        self.llm = ChatOpenAI(
            model=llm_model,
            temperature=0.1,  # Low temperature for consistent Q&A generation
            max_tokens=500
        )
        
        # Investment themes for Q&A generation
        self.investment_themes = {
            "financial_performance": [
                "revenue growth", "profitability", "cash flow", "guidance", 
                "margins", "expenses", "earnings"
            ],
            "clinical_progress": [
                "trial results", "patient enrollment", "efficacy data", 
                "safety profile", "regulatory milestones", "FDA approval"
            ],
            "commercial_execution": [
                "product launch", "market access", "sales performance",
                "payer acceptance", "competitive positioning"
            ],
            "pipeline_development": [
                "R&D progress", "new indications", "manufacturing scale-up",
                "partnership opportunities", "intellectual property"
            ],
            "regulatory_milestones": [
                "FDA interactions", "label expansion", "approval timelines",
                "regulatory strategy", "compliance"
            ]
        }
    
    def generate_questions_from_chunk(self, chunk: Dict[str, Any], num_questions: int = 3) -> List[Dict[str, Any]]:
        """
        Generate investment-focused questions from a transcript chunk
        
        Args:
            chunk: Transcript chunk with content and metadata
            num_questions: Number of questions to generate
            
        Returns:
            List of generated Q&A pairs
        """
        content = chunk.get('content', '')
        quarter = chunk.get('quarter', 'Unknown')
        call_type = chunk.get('call_type', 'Unknown')
        topics = chunk.get('topics', [])
        
        # Select relevant investment theme
        primary_theme = self._select_primary_theme(content, topics)
        
        # Generate questions using LLM
        system_prompt = f"""You are a biotech investment analyst creating evaluation questions from earnings transcript content.

**Your Task:** Generate {num_questions} investment-focused questions that can be answered using the provided transcript chunk.

**Investment Focus:** {primary_theme}
**Question Types:** Mix of factual, analytical, and strategic questions
**Quality Standards:**
- Questions must be answerable from the given content
- Focus on investment decision-making insights
- Include specific metrics, timelines, or strategic details
- Avoid generic or overly broad questions

**Format:** Return as JSON array with objects containing 'question' and 'expected_answer' fields."""

        human_prompt = f"""**Transcript Context:**
Quarter: {quarter}
Call Type: {call_type}
Content: {content}

Generate {num_questions} high-quality investment research questions with their answers based on this content."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
            
            response = self.llm.invoke(messages)
            
            # Parse JSON response
            qa_pairs = self._parse_qa_response(response.content)
            
            # Add metadata to each Q&A pair
            for qa in qa_pairs:
                qa.update({
                    "source_chunk_id": chunk.get('chunk_id', ''),
                    "quarter": quarter,
                    "call_type": call_type,
                    "investment_theme": primary_theme,
                    "topics": topics,
                    "context": content,
                    "similarity_score": chunk.get('similarity_score', 0.0),
                    "generated_at": datetime.now().isoformat()
                })
            
            return qa_pairs
            
        except Exception as e:
            print(f"❌ Error generating questions for chunk: {str(e)}")
            return []
    
    def _select_primary_theme(self, content: str, topics: List[Dict[str, Any]]) -> str:
        """Select primary investment theme based on content and topics"""
        content_lower = content.lower()
        
        # Map topics to investment themes
        if topics:
            topic_categories = [t.get('category', '') for t in topics]
            if 'financial' in topic_categories:
                return "financial_performance"
            elif 'clinical' in topic_categories:
                return "clinical_progress"
            elif 'commercial' in topic_categories:
                return "commercial_execution"
            elif 'regulatory' in topic_categories:
                return "regulatory_milestones"
        
        # Fallback: analyze content keywords
        for theme, keywords in self.investment_themes.items():
            if sum(1 for keyword in keywords if keyword in content_lower) >= 2:
                return theme
        
        return "financial_performance"  # Default theme
    
    def _parse_qa_response(self, response_content: str) -> List[Dict[str, Any]]:
        """Parse LLM response into structured Q&A pairs"""
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', response_content, re.DOTALL)
            if json_match:
                qa_data = json.loads(json_match.group())
                return qa_data
            else:
                # Fallback: manual parsing
                return self._manual_parse_qa(response_content)
        except Exception as e:
            print(f"⚠️  JSON parsing failed, trying manual parsing: {str(e)}")
            return self._manual_parse_qa(response_content)
    
    def _manual_parse_qa(self, content: str) -> List[Dict[str, Any]]:
        """Manual parsing fallback for Q&A pairs"""
        qa_pairs = []
        lines = content.split('\n')
        
        current_question = ""
        current_answer = ""
        in_answer = False
        
        for line in lines:
            line = line.strip()
            if line.startswith(('Question:', 'Q:', '1.', '2.', '3.')):
                if current_question and current_answer:
                    qa_pairs.append({
                        "question": current_question.strip(),
                        "expected_answer": current_answer.strip()
                    })
                current_question = line.split(':', 1)[-1].strip()
                current_answer = ""
                in_answer = False
            elif line.startswith(('Answer:', 'A:')):
                current_answer = line.split(':', 1)[-1].strip()
                in_answer = True
            elif in_answer and line:
                current_answer += " " + line
        
        # Add final Q&A pair
        if current_question and current_answer:
            qa_pairs.append({
                "question": current_question.strip(),
                "expected_answer": current_answer.strip()
            })
        
        return qa_pairs[:3]  # Limit to 3 pairs
    
    def generate_evaluation_dataset(self, transcript_chunks: List[Dict[str, Any]], target_size: int = 100) -> List[Dict[str, Any]]:
        """
        Generate comprehensive evaluation dataset from transcript chunks
        
        Args:
            transcript_chunks: List of transcript chunks
            target_size: Target number of Q&A pairs
            
        Returns:
            List of Q&A pairs for evaluation
        """
        print(f"🔬 Generating {target_size} Q&A pairs for RAGAS evaluation...")
        
        evaluation_dataset = []
        chunks_per_qa = max(1, len(transcript_chunks) // target_size)
        
        # Sample chunks for diverse coverage
        sampled_chunks = self._sample_diverse_chunks(transcript_chunks, target_size // 2)
        
        for i, chunk in enumerate(sampled_chunks):
            print(f"📝 Processing chunk {i+1}/{len(sampled_chunks)}")
            
            # Generate 2-3 questions per chunk
            questions_per_chunk = 2 if len(sampled_chunks) > target_size // 2 else 3
            qa_pairs = self.generate_questions_from_chunk(chunk, questions_per_chunk)
            
            evaluation_dataset.extend(qa_pairs)
            
            if len(evaluation_dataset) >= target_size:
                break
        
        print(f"✅ Generated {len(evaluation_dataset)} Q&A pairs")
        return evaluation_dataset[:target_size]
    
    def _sample_diverse_chunks(self, chunks: List[Dict[str, Any]], sample_size: int) -> List[Dict[str, Any]]:
        """Sample chunks for maximum diversity across quarters and topics"""
        
        # Group by quarter and topic
        quarter_groups = {}
        for chunk in chunks:
            quarter = chunk.get('quarter', 'Unknown')
            if quarter not in quarter_groups:
                quarter_groups[quarter] = []
            quarter_groups[quarter].append(chunk)
        
        # Sample evenly from each quarter
        sampled_chunks = []
        chunks_per_quarter = max(1, sample_size // len(quarter_groups))
        
        for quarter, quarter_chunks in quarter_groups.items():
            # Sort by similarity score to get highest quality chunks
            quarter_chunks.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
            sampled_chunks.extend(quarter_chunks[:chunks_per_quarter])
        
        # Shuffle for random order
        random.shuffle(sampled_chunks)
        return sampled_chunks[:sample_size]
    
    def save_dataset(self, dataset: List[Dict[str, Any]], filename: str) -> str:
        """Save generated dataset to JSON file"""
        filepath = f"data/{filename}"
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        print(f"💾 Saved {len(dataset)} Q&A pairs to {filepath}")
        return filepath