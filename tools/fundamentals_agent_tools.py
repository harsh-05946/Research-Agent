"""
Tools for Fundamentals & Market Positioning Agent.
"""
from tools.tavily_tools import TavilyOverviewTool, TavilyStrategyNewsTool
from typing import List, Dict, Any


class FundamentalsResearchTools:
    """Tools collection for Fundamentals & Market Positioning Agent."""
    
    def __init__(self, tavily_overview: TavilyOverviewTool, tavily_strategy: TavilyStrategyNewsTool):
        self.tavily_overview = tavily_overview
        self.tavily_strategy = tavily_strategy
    
    async def search_fundamentals(self, company_name: str, with_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search for fundamentals data.
        
        Args:
            company_name: Company name
            with_data: With Intelligence data from state (strategies, asset classes, etc.)
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # Tavily overview search
        overview_results = await self.tavily_overview.search_overview(company_name)
        for result in overview_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "fundamentals_data"
            })
        
        # Tavily strategy search
        strategy_results = await self.tavily_strategy.search_strategy(company_name)
        for result in strategy_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "fundamentals_data"
            })
        
        # Add With Intelligence data if available
        if with_data:
            strategies = with_data.get("strategies", [])
            asset_classes = with_data.get("asset_classes", [])
            if strategies or asset_classes:
                evidence.append({
                    "source": "With Intelligence",
                    "source_type": "with_intelligence",
                    "content": f"Strategies: {', '.join(strategies)}. Asset Classes: {', '.join(asset_classes)}",
                    "data_tag": "fundamentals_data",
                    "precedence_level": 1  # Highest precedence
                })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_overview.close()
        await self.tavily_strategy.close()
