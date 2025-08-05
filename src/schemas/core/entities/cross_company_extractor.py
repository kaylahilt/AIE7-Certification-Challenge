"""
Cross-Company Intelligence Metadata Extractor

Extracts and enriches metadata for competitive intelligence without creating separate collections.
"""

import re
from typing import Dict, List, Any, Set
from dataclasses import dataclass
from enum import Enum

class RelationshipType(Enum):
    COMPETITOR = "competitor"
    PARTNER = "partner" 
    SUPPLIER = "supplier"
    CUSTOMER = "customer"
    ACQUIRER = "acquirer"
    TARGET = "target"
    BENCHMARK = "benchmark"

class ContextType(Enum):
    CLINICAL_COMPARISON = "clinical_comparison"
    FINANCIAL_BENCHMARK = "financial_benchmark"
    MARKET_POSITION = "market_position"
    PARTNERSHIP_MENTION = "partnership_mention"
    COMPETITIVE_THREAT = "competitive_threat"
    REGULATORY_REFERENCE = "regulatory_reference"

@dataclass
class CompanyMention:
    """Structured company mention with context"""
    ticker: str
    company_name: str
    relationship_type: RelationshipType
    context_type: ContextType
    sentiment: str  # positive, negative, neutral
    confidence: float
    surrounding_text: str

class CrossCompanyExtractor:
    """Extract cross-company intelligence metadata from transcript chunks"""
    
    def __init__(self):
        # Biotech company mapping (expandable)
        self.company_map = {
            # Neuromuscular/Gene Therapy
            "SRPT": ["Sarepta", "Sarepta Therapeutics"],
            "GILD": ["Gilead", "Gilead Sciences", "Kite Pharma"],
            "AMGN": ["Amgen"],
            "VRTX": ["Vertex", "Vertex Pharmaceuticals"],
            "BIIB": ["Biogen", "Biogen Inc"],
            "IONS": ["Ionis", "Ionis Pharmaceuticals"],
            "FOLD": ["Amicus", "Amicus Therapeutics"],
            "RARE": ["Ultragenyx", "Ultragenyx Pharmaceutical"],
            "SGMO": ["Sangamo", "Sangamo Therapeutics"],
            "EDIT": ["Editas", "Editas Medicine"],
            "CRSP": ["CRISPR", "CRISPR Therapeutics"],
            "NTLA": ["Intellia", "Intellia Therapeutics"]
        }
        
        # Reverse mapping for quick lookup
        self.name_to_ticker = {}
        for ticker, names in self.company_map.items():
            for name in names:
                self.name_to_ticker[name.lower()] = ticker
    
    def extract_company_mentions(self, 
                                content: str, 
                                primary_company: str) -> List[CompanyMention]:
        """Extract all company mentions with relationship context"""
        
        mentions = []
        content_lower = content.lower()
        
        for ticker, names in self.company_map.items():
            if ticker == primary_company:
                continue  # Skip self-references
                
            for name in names:
                if name.lower() in content_lower:
                    mention = self._analyze_company_mention(
                        content=content,
                        ticker=ticker,
                        company_name=name,
                        primary_company=primary_company
                    )
                    if mention:
                        mentions.append(mention)
        
        return mentions
    
    def _analyze_company_mention(self, 
                                content: str, 
                                ticker: str,
                                company_name: str, 
                                primary_company: str) -> CompanyMention:
        """Analyze the context and relationship of a company mention"""
        
        # Find the mention and surrounding context
        mention_pos = content.lower().find(company_name.lower())
        if mention_pos == -1:
            return None
            
        # Extract surrounding context (±100 characters)
        start = max(0, mention_pos - 100)
        end = min(len(content), mention_pos + len(company_name) + 100)
        surrounding_text = content[start:end]
        
        # Determine relationship type
        relationship_type = self._classify_relationship(surrounding_text, ticker, primary_company)
        
        # Determine context type
        context_type = self._classify_context(surrounding_text)
        
        # Sentiment analysis
        sentiment = self._analyze_sentiment(surrounding_text)
        
        # Confidence scoring
        confidence = self._calculate_confidence(surrounding_text, relationship_type, context_type)
        
        return CompanyMention(
            ticker=ticker,
            company_name=company_name,
            relationship_type=relationship_type,
            context_type=context_type,
            sentiment=sentiment,
            confidence=confidence,
            surrounding_text=surrounding_text
        )
    
    def _classify_relationship(self, text: str, ticker: str, primary_company: str) -> RelationshipType:
        """Classify the relationship between companies"""
        
        text_lower = text.lower()
        
        # Competition indicators
        competitive_terms = ["competitor", "competing", "versus", "vs", "against", "alternative", 
                           "market share", "differentiate", "advantage", "outperform"]
        if any(term in text_lower for term in competitive_terms):
            return RelationshipType.COMPETITOR
        
        # Partnership indicators  
        partnership_terms = ["partner", "collaboration", "alliance", "joint", "together",
                            "licensing", "agreement", "deal"]
        if any(term in text_lower for term in partnership_terms):
            return RelationshipType.PARTNER
        
        # Benchmark indicators
        benchmark_terms = ["compared to", "similar to", "like", "peers", "industry"]
        if any(term in text_lower for term in benchmark_terms):
            return RelationshipType.BENCHMARK
        
        return RelationshipType.COMPETITOR  # Default assumption in biotech
    
    def _classify_context(self, text: str) -> ContextType:
        """Classify the context of the company mention"""
        
        text_lower = text.lower()
        
        # Clinical context
        clinical_terms = ["trial", "study", "efficacy", "safety", "patient", "therapy", 
                         "treatment", "clinical", "fda", "regulatory", "approval"]
        if any(term in text_lower for term in clinical_terms):
            return ContextType.CLINICAL_COMPARISON
        
        # Financial context
        financial_terms = ["revenue", "sales", "profit", "margin", "cost", "price", 
                          "market", "growth", "guidance", "earnings"]
        if any(term in text_lower for term in financial_terms):
            return ContextType.FINANCIAL_BENCHMARK
        
        # Partnership context
        partnership_terms = ["partnership", "collaboration", "deal", "agreement", "license"]
        if any(term in text_lower for term in partnership_terms):
            return ContextType.PARTNERSHIP_MENTION
        
        return ContextType.MARKET_POSITION  # Default
    
    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis for company mentions"""
        
        text_lower = text.lower()
        
        positive_indicators = ["better", "superior", "advantage", "leader", "strong", 
                             "successful", "growth", "opportunity", "partnership"]
        negative_indicators = ["behind", "inferior", "challenge", "threat", "risk",
                             "concern", "decline", "loss", "competition"]
        
        positive_score = sum(1 for word in positive_indicators if word in text_lower)
        negative_score = sum(1 for word in negative_indicators if word in text_lower)
        
        if positive_score > negative_score:
            return "positive"
        elif negative_score > positive_score:
            return "negative"
        else:
            return "neutral"
    
    def _calculate_confidence(self, text: str, relationship: RelationshipType, 
                            context: ContextType) -> float:
        """Calculate confidence score for the extracted relationship"""
        
        confidence = 0.5  # Base confidence
        
        # Boost confidence for explicit relationship terms
        if relationship == RelationshipType.COMPETITOR and "competitor" in text.lower():
            confidence += 0.3
        elif relationship == RelationshipType.PARTNER and "partner" in text.lower():
            confidence += 0.3
        
        # Boost confidence for specific context
        if context == ContextType.CLINICAL_COMPARISON and "trial" in text.lower():
            confidence += 0.2
        elif context == ContextType.FINANCIAL_BENCHMARK and "revenue" in text.lower():
            confidence += 0.2
        
        return min(confidence, 1.0)
    
    def enrich_chunk_metadata(self, chunk: Dict[str, Any], 
                            primary_company: str) -> Dict[str, Any]:
        """Enrich chunk metadata with cross-company intelligence"""
        
        content = chunk.get('content', '')
        company_mentions = self.extract_company_mentions(content, primary_company)
        
        # Enhanced metadata
        chunk['cross_company_intelligence'] = {
            'mentioned_companies': [m.ticker for m in company_mentions],
            'competitor_mentions': [m for m in company_mentions 
                                  if m.relationship_type == RelationshipType.COMPETITOR],
            'partner_mentions': [m for m in company_mentions 
                               if m.relationship_type == RelationshipType.PARTNER],
            'clinical_comparisons': [m for m in company_mentions 
                                   if m.context_type == ContextType.CLINICAL_COMPARISON],
            'financial_benchmarks': [m for m in company_mentions 
                                   if m.context_type == ContextType.FINANCIAL_BENCHMARK],
            'total_cross_references': len(company_mentions)
        }
        
        return chunk

# Usage example
def demonstrate_cross_company_extraction():
    """Demonstrate cross-company metadata extraction"""
    
    extractor = CrossCompanyExtractor()
    
    sample_chunk = {
        'content': """In terms of competitive landscape, we continue to see strong 
        performance versus Gilead's gene therapy approaches. While Amgen has shown 
        some promising clinical trial results, our ELEVIDYS data demonstrates superior 
        efficacy in the DMD patient population. We're also exploring potential partnerships 
        with Vertex Pharmaceuticals for next-generation therapies.""",
        'quarter': 'Q3_2024',
        'company': 'SRPT'
    }
    
    enriched_chunk = extractor.enrich_chunk_metadata(sample_chunk, 'SRPT')
    
    print("Cross-Company Intelligence:")
    intel = enriched_chunk['cross_company_intelligence']
    print(f"Mentioned Companies: {intel['mentioned_companies']}")
    print(f"Competitors: {[m.ticker for m in intel['competitor_mentions']]}")
    print(f"Partners: {[m.ticker for m in intel['partner_mentions']]}")
    print(f"Clinical Comparisons: {len(intel['clinical_comparisons'])}")

if __name__ == "__main__":
    demonstrate_cross_company_extraction()