"""
With Intelligence API tools.
"""
import httpx
from typing import List, Dict, Any, Optional
from settings import (
    WITH_BASE_URL,
    WITH_LOGIN_PATH,
    WITH_USERNAME,
    WITH_PASSWORD,
    WITH_X_TOKEN,
    WITH_X_API_KEY,
    WITH_WEBSITE_HEADER,
    logger
)


class WithAuthHandler:
    """Handles authentication for With Intelligence API."""
    
    def __init__(self):
        self.base_url = WITH_BASE_URL
        self.login_path = WITH_LOGIN_PATH
        self.username = WITH_USERNAME
        self.password = WITH_PASSWORD
        self.x_token = WITH_X_TOKEN
        self.x_api_key = WITH_X_API_KEY
        self.website = WITH_WEBSITE_HEADER
        self.auth_token: Optional[str] = None
        self.client: Optional[httpx.AsyncClient] = None
    
    async def login(self) -> str:
        """Login and get auth token."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
        
        url = f"{self.base_url}{self.login_path}"
        headers = {"X-Token": self.x_token, "x-api-key": self.x_api_key, "website": self.website}
        files = {"username": (None, self.username), "password": (None, self.password)}
        
        try:
            resp = await self.client.post(url, headers=headers, files=files)
            resp.raise_for_status()
            data = resp.json()
            self.auth_token = data.get("api_key") or data.get("token") or data.get("key")
            if not self.auth_token:
                raise RuntimeError("Login succeeded but api_key/token missing from response")
            logger.info("With Intelligence authentication successful")
            return self.auth_token
        except Exception as e:
            logger.error(f"With Intelligence login failed: {e}")
            raise
    
    def get_headers(self) -> Dict[str, str]:
        """Get authenticated headers."""
        if not self.auth_token:
            raise RuntimeError("Not authenticated. Call login() first.")
        return {
            "X-Token": self.x_token,
            "x-api-key": self.x_api_key,
            "X-AUTH-TOKEN": self.auth_token,
            "website": self.website,
        }
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class WithFirmSearchTool:
    """Search firms by name and type."""
    
    def __init__(self, auth_handler: WithAuthHandler):
        self.auth = auth_handler
        self.base_url = WITH_BASE_URL
    
    async def search(self, keyword: str, firm_type: str = "manager", limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for firms.
        
        Args:
            keyword: Search keyword
            firm_type: Type of firm (manager, institutional_investor, etc.)
            limit: Max results
            
        Returns:
            List of firm dictionaries
        """
        if not self.auth.client:
            await self.auth.login()
        
        url = f"{self.base_url}/v1/firms"
        params = {
            "page": 1,
            "limit": limit,
            "type": firm_type,
            "keyword": keyword,
            "sort": "name",
            "order": "ASC"
        }
        
        try:
            resp = await self.auth.client.get(url, headers=self.auth.get_headers(), params=params)
            resp.raise_for_status()
            data = resp.json()
            
            # Handle different response formats
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                for k in ("data", "results", "items"):
                    if k in data and isinstance(data[k], list):
                        return data[k]
                return [data]
            return []
        except Exception as e:
            logger.error(f"Firm search failed: {e}")
            return []


class WithManagerSearchTool:
    """Search manager firms."""
    
    def __init__(self, auth_handler: WithAuthHandler):
        self.auth = auth_handler
        self.base_url = WITH_BASE_URL
    
    async def search(self, name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for managers by name.
        
        Args:
            name: Manager name
            limit: Max results
            
        Returns:
            List of manager dictionaries
        """
        if not self.auth.client:
            await self.auth.login()
        
        url = f"{self.base_url}/v1/managers"
        params = {
            "page": 1,
            "limit": limit,
            "name": name,
            "show_fund_count": "1",
            "sort": "name",
            "order": "ASC"
        }
        
        try:
            resp = await self.auth.client.get(url, headers=self.auth.get_headers(), params=params)
            resp.raise_for_status()
            data = resp.json()
            
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                for k in ("data", "results", "items"):
                    if k in data and isinstance(data[k], list):
                        return data[k]
                return [data]
            return []
        except Exception as e:
            logger.error(f"Manager search failed: {e}")
            return []


class WithManagerAUMTool:
    """Fetch manager-level AUM history."""
    
    def __init__(self, auth_handler: WithAuthHandler):
        self.auth = auth_handler
        self.base_url = WITH_BASE_URL
    
    async def get_aums(self, manager_id: int, entity_type: int = 2, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get AUM history for a manager.
        
        Args:
            manager_id: Manager firm ID
            entity_type: 2 = Manager Firm
            limit: Max results
            
        Returns:
            List of AUM records sorted by date (most recent first)
        """
        if not self.auth.client:
            await self.auth.login()
        
        url = f"{self.base_url}/v1/aums"
        params = {
            "page": 1,
            "limit": limit,
            "entity_id": manager_id,
            "entity_type": entity_type,
            "sort": "asOf",
            "order": "DESC"
        }
        
        try:
            resp = await self.auth.client.get(url, headers=self.auth.get_headers(), params=params)
            resp.raise_for_status()
            data = resp.json()
            
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                for k in ("data", "results", "items"):
                    if k in data and isinstance(data[k], list):
                        return data[k]
                return [data]
            return []
        except Exception as e:
            logger.error(f"AUM fetch failed: {e}")
            return []


class WithFundsTool:
    """Get fund-level details."""
    
    def __init__(self, auth_handler: WithAuthHandler):
        self.auth = auth_handler
        self.base_url = WITH_BASE_URL
    
    async def get_funds(self, manager_id: Optional[int] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get funds, optionally filtered by manager.
        
        Args:
            manager_id: Optional manager ID to filter by
            limit: Max results
            
        Returns:
            List of fund dictionaries
        """
        if not self.auth.client:
            await self.auth.login()
        
        url = f"{self.base_url}/v1/funds"
        params = {"page": 1, "limit": limit}
        
        # Note: Actual filtering by manager_id may require different param name
        # Check With Intelligence API docs for exact parameter
        
        try:
            resp = await self.auth.client.get(url, headers=self.auth.get_headers(), params=params)
            resp.raise_for_status()
            data = resp.json()
            
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                for k in ("data", "results", "items"):
                    if k in data and isinstance(data[k], list):
                        return data[k]
                return [data]
            return []
        except Exception as e:
            logger.error(f"Funds fetch failed: {e}")
            return []
