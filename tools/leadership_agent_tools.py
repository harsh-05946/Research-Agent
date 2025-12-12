"""
Tools for Leadership & Executives Agent.
"""
from tools.proapis_tools import ProAPIsPeopleSearchTool
from tools.tavily_tools import TavilyLeadershipTool
from typing import List, Dict, Any


class LeadershipResearchTools:
    """Tools collection for Leadership & Executives Agent."""
    
    def __init__(self, proapis_people: ProAPIsPeopleSearchTool, tavily_leadership: TavilyLeadershipTool):
        self.proapis_people = proapis_people
        self.tavily_leadership = tavily_leadership
    
    async def search_leadership(self, company_name: str, linkedin_url: str = None) -> List[Dict[str, Any]]:
        """
        Search for leadership data.
        
        Args:
            company_name: Company name
            linkedin_url: Optional LinkedIn URL
            
        Returns:
            List of evidence items
        """
        evidence = []
        
        # ProAPIs people search
        people_results = await self.proapis_people.search(
            company_name=company_name,
            title="Partner OR Founder OR CEO OR CIO OR Managing Director",
            limit=10
        )
        for person in people_results:
            evidence.append({
                "source": "ProAPIs (LinkedIn)",
                "source_type": "proapis",
                "content": f"{person.get('name', 'Unknown')} - {person.get('title', 'Unknown')}",
                "url": person.get("profile_url"),
                "data_tag": "leadership_data",
                "precedence_level": 2
            })
        
        # Tavily leadership search
        leadership_results = await self.tavily_leadership.search_leadership(company_name)
        for result in leadership_results:
            evidence.append({
                "source": "Tavily",
                "source_type": "tavily",
                "content": result.get("content", ""),
                "url": result.get("url"),
                "data_tag": "leadership_data",
                "precedence_level": 2
            })
        
        return evidence
    
    async def close(self):
        """Close all tool connections."""
        await self.tavily_leadership.close()
