"""
Tools for Outlook, Strategy & Aspirations Agent.
"""
from tools.tavily_tools import TavilyStrategyNewsTool
from typing import List, Dict, Any


class OutlookStrategyResearchTools:
    """Tools collection for Outlook, Strategy & Aspirations Agent."""
    
    def __init__(self, tavily_strategy: TavilyStrategyNewsTool):
        self.tavily_strategy = tavily_strategy
    
    async def search_outlook(self, company_name: str) -> List[Dict[str, Any]]:
        """
        Search for outlook and strategy data.
        
        Args:
            company_name: Company name
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # Tavily strategy search
        strategy_results = await self.tavily_strategy.search_strategy(company_name, time_range="year")
        for result in strategy_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "outlook_data"
            })
        
        # Tavily news search for recent announcements
        news_results = await self.tavily_strategy.search_news(company_name, time_range="month")
        for result in news_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "outlook_data"
            })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_strategy.close()
