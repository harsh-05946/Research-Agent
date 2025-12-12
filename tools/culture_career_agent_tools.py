"""
Tools for Culture & Career Growth Agent.
"""
from tools.tavily_tools import TavilyCultureReviewsTool, TavilyOverviewTool
from tools.proapis_tools import ProAPIsPeopleSearchTool
from typing import List, Dict, Any, Optional


class CultureCareerResearchTools:
    """Tools collection for Culture & Career Growth Agent."""
    
    def __init__(
        self,
        tavily_culture: TavilyCultureReviewsTool,
        tavily_overview: TavilyOverviewTool,
        proapis_people: Optional[ProAPIsPeopleSearchTool] = None
    ):
        self.tavily_culture = tavily_culture
        self.tavily_overview = tavily_overview
        self.proapis_people = proapis_people  # Optional
    
    async def search_culture(self, company_name: str) -> List[Dict[str, Any]]:
        """
        Search for culture and career data.
        
        Args:
            company_name: Company name
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # Tavily culture/reviews search
        culture_results = await self.tavily_culture.search_culture(company_name)
        for result in culture_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "company_culture_data"
            })
        
        # Tavily overview for careers page
        overview_results = await self.tavily_overview.search_overview(company_name)
        for result in overview_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "career_growth_data"
            })
        
        # Optional: ProAPIs for team composition
        if self.proapis_people:
            team_results = await self.proapis_people.search(
                company_name=company_name,
                limit=20
            )
            if team_results:
                evidence.append({
                    "source": "ProAPIs (LinkedIn)",
                    "source_type": "proapis",
                    "content": f"Team size: ~{len(team_results)} employees found on LinkedIn",
                    "data_tag": "career_growth_data"
                })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_culture.close()
        await self.tavily_overview.close()
