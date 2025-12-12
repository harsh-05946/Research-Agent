"""
Tools for Founding Story Agent.
"""
from tools.tavily_tools import TavilyOverviewTool, TavilyStrategyNewsTool
from tools.proapis_tools import ProAPIsPeopleSearchTool
from typing import List, Dict, Any


class FoundingStoryResearchTools:
    """Tools collection for Founding Story Agent."""
    
    def __init__(
        self,
        tavily_overview: TavilyOverviewTool,
        tavily_strategy: TavilyStrategyNewsTool,
        proapis_people: ProAPIsPeopleSearchTool
    ):
        self.tavily_overview = tavily_overview
        self.tavily_strategy = tavily_strategy
        self.proapis_people = proapis_people
    
    async def search_founding_story(self, company_name: str) -> List[Dict[str, Any]]:
        """
        Search for founding story data.
        
        Args:
            company_name: Company name
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # Tavily overview for founding information
        overview_results = await self.tavily_overview.search_overview(company_name)
        for result in overview_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "founding_story_data"
            })
        
        # Tavily strategy/news for founding stories
        strategy_results = await self.tavily_strategy.search_strategy(company_name, time_range="year")
        for result in strategy_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "founding_story_data"
            })
        
        # ProAPIs for founder profiles
        founder_results = await self.proapis_people.search(
            company_name=company_name,
            title="Founder",
            limit=5
        )
        for person in founder_results:
            evidence.append({
                "source": "ProAPIs (LinkedIn)",
                "source_type": "proapis",
                "content": f"Founder: {person.get('name', 'Unknown')}",
                "url": person.get("profile_url"),
                "data_tag": "founders_data"
            })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_overview.close()
        await self.tavily_strategy.close()
