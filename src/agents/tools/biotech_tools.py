"""
Biotech research tools for investment analysis agents.

This module provides a comprehensive toolkit for biotech investment research,
integrating official LangChain tools with specialized biotech data sources.
"""

from typing import Dict, List, Any, Optional
from langchain.tools import Tool
from langchain_community.utilities import ArxivAPIWrapper
from langchain_community.tools import PubmedQueryRun
from langchain_tavily import TavilySearch
import os
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv()

class BiotechToolkit:
    """Comprehensive toolkit for biotech investment research"""
    
    def __init__(self):
        """Initialize all biotech research tools"""
        # Core scientific tools (always available)
        self.arxiv = ArxivAPIWrapper()
        self.pubmed = PubmedQueryRun()
        
        # News search tools
        self.tavily_search = TavilySearch(
            max_results=5,
            topic="news",
            search_depth="advanced"
        )
        print("✅ Tavily search tool initialized")
        
    def get_all_tools(self) -> List[Tool]:
        """Get all available biotech research tools"""
        return [
            self._create_pubmed_tool(),
            self._create_arxiv_tool(),
            self._create_biotech_news_tool()
        ]
    
    def _create_pubmed_tool(self) -> Tool:
        """Create PubMed search tool using official LangChain tool"""
        return Tool(
            name="pubmed_search",
            description="Search PubMed for scientific literature related to biotech research, clinical trials, and drug development",
            func=lambda query: f"PubMed search results for '{query}':\n{self.pubmed.run(query)}"
        )
    

    
    def _create_arxiv_tool(self) -> Tool:
        """Create arXiv scientific paper search tool"""
        return Tool(
            name="arxiv_search",
            description="Search arXiv for pre-print scientific papers related to biotechnology and life sciences",
            func=lambda query: f"arXiv search results for '{query}':\n{self.arxiv.run(query)}"
        )
    
    def _create_biotech_news_tool(self) -> Tool:
        """Create biotech news search tool using Tavily"""
        
        def search_biotech_news(query: str) -> str:
            """Search for recent biotech news using Tavily"""
            # Biotech news via Tavily with domain focus
            tavily_result = self.tavily_search.invoke({
                "query": f"{query} biotech pharmaceutical",
                "include_domains": ["fiercebiotech.com", "biopharmadive.com", "statnews.com", "biospace.com", "endpoints.com"]
            })
            
            return f"Recent biotech news for '{query}':\n\n📰 {tavily_result}"
        
        return Tool(
            name="biotech_news",
            description="Search for recent biotech industry news and company-specific updates using Tavily",
            func=search_biotech_news
        )