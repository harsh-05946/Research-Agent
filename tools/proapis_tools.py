"""
ProAPIs tools for LinkedIn data scraping.
"""
import httpx
from typing import List, Dict, Any, Optional
from settings import PROAPIS_API_KEY, PROAPIS_BASE_URL, logger


class ProAPIsAuthHandler:
    """Handle ProAPIs authentication."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or PROAPIS_API_KEY
        self.base_url = PROAPIS_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    def get_headers(self) -> Dict[str, str]:
        """Get authenticated headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class ProAPIsCompanySearchTool:
    """Search companies on LinkedIn via ProAPIs."""
    
    def __init__(self, auth_handler: ProAPIsAuthHandler):
        self.auth = auth_handler
        self.base_url = PROAPIS_BASE_URL
    
    async def search(self, company_name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for companies.
        
        Args:
            company_name: Company name to search
            limit: Max results
            
        Returns:
            List of company dictionaries
        """
        await self.auth._ensure_client()
        
        # Note: Exact endpoint path depends on ProAPIs documentation
        # This is a placeholder structure
        url = f"{self.base_url}/company/search"
        payload = {
            "query": company_name,
            "limit": limit
        }
        
        try:
            resp = await self.auth.client.post(
                url,
                json=payload,
                headers=self.auth.get_headers()
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("results", []) if isinstance(data, dict) else data
        except Exception as e:
            logger.error(f"ProAPIs company search failed for '{company_name}': {e}")
            return []


class ProAPIsPeopleSearchTool:
    """Search people on LinkedIn via ProAPIs."""
    
    def __init__(self, auth_handler: ProAPIsAuthHandler):
        self.auth = auth_handler
        self.base_url = PROAPIS_BASE_URL
    
    async def search(
        self,
        company_name: Optional[str] = None,
        title: Optional[str] = None,
        name: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for people.
        
        Args:
            company_name: Filter by company
            title: Filter by job title
            name: Search by person name
            limit: Max results
            
        Returns:
            List of person dictionaries
        """
        await self.auth._ensure_client()
        
        # Note: Exact endpoint path depends on ProAPIs documentation
        url = f"{self.base_url}/people/search"
        payload = {"limit": limit}
        
        if company_name:
            payload["company"] = company_name
        if title:
            payload["title"] = title
        if name:
            payload["name"] = name
        
        try:
            resp = await self.auth.client.post(
                url,
                json=payload,
                headers=self.auth.get_headers()
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("results", []) if isinstance(data, dict) else data
        except Exception as e:
            logger.error(f"ProAPIs people search failed: {e}")
            return []
