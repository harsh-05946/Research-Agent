"""
Tavily search API tools.
"""
import httpx
from typing import List, Dict, Any, Optional
from settings import TAVILY_API_KEY, TAVILY_BASE_URL, logger


class TavilyBaseTool:
    """Base class for Tavily search tools."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or TAVILY_API_KEY
        self.base_url = TAVILY_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    async def search(
        self,
        query: str,
        topic: str = "general",
        search_depth: str = "basic",
        max_results: int = 5,
        include_answer: bool = False,
        time_range: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform Tavily search.
        
        Args:
            query: Search query
            topic: "general", "news", or "finance"
            search_depth: "basic" or "advanced"
            max_results: Number of results (0-20)
            include_answer: Include AI-generated answer
            time_range: "day", "week", "month", "year"
            
        Returns:
            List of search results
        """
        await self._ensure_client()
        
        url = f"{self.base_url}/search"
        payload = {
            "query": query,
            "topic": topic,
            "search_depth": search_depth,
            "max_results": max_results,
            "include_answer": include_answer,
        }
        
        if time_range:
            payload["time_range"] = time_range
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        try:
            resp = await self.client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Tavily search failed for query '{query}': {e}")
            return []
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class TavilyOverviewTool(TavilyBaseTool):
    """General company overview search."""
    
    async def search_overview(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for company overview information."""
        query = f"{company_name} company overview business description"
        return await self.search(query, topic="general", max_results=5)


class TavilyLeadershipTool(TavilyBaseTool):
    """Leadership and executives search."""
    
    async def search_leadership(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for leadership and executive information."""
        query = f"{company_name} executives leadership team founders partners"
        return await self.search(query, topic="general", max_results=5)


class TavilyAUMTool(TavilyBaseTool):
    """AUM mentions search."""
    
    async def search_aum(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for AUM mentions."""
        query = f"{company_name} assets under management AUM"
        return await self.search(query, topic="finance", max_results=5)


class TavilyStrategyNewsTool(TavilyBaseTool):
    """Strategy, outlook, and news search."""
    
    async def search_strategy(self, company_name: str, time_range: str = "year") -> List[Dict[str, Any]]:
        """Search for strategy and news."""
        query = f"{company_name} strategy investment approach market positioning"
        return await self.search(query, topic="news", max_results=5, time_range=time_range)
    
    async def search_news(self, company_name: str, time_range: str = "month") -> List[Dict[str, Any]]:
        """Search for recent news."""
        query = f"{company_name} news announcements expansion fund launch"
        return await self.search(query, topic="news", max_results=5, time_range=time_range)


class TavilyCultureReviewsTool(TavilyBaseTool):
    """Culture and career reviews search."""
    
    async def search_culture(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for culture and career information."""
        query = f"{company_name} company culture work environment employee reviews careers"
        return await self.search(query, topic="general", max_results=5)
