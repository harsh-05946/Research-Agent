"""
Financial tools for SEC and FMP APIs.
"""
import httpx
from typing import List, Dict, Any, Optional
from settings import SEC_API_KEY, SEC_API_BASE_URL, FMP_API_KEY, FMP_BASE_URL, logger


class SEC13FTool:
    """Fetch 13F filings by CIK."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or SEC_API_KEY
        self.base_url = SEC_API_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_filings(self, cik: str) -> List[Dict[str, Any]]:
        """
        Get 13F filings for a CIK.
        
        Args:
            cik: Central Index Key
            
        Returns:
            List of 13F filing records
        """
        await self._ensure_client()
        
        # Note: Actual SEC API implementation depends on sec-api.io SDK
        # This is a placeholder structure
        try:
            # Placeholder - actual implementation would use sec-api.io QueryAPI
            logger.warning("SEC 13F tool not fully implemented - requires sec-api.io SDK")
            return []
        except Exception as e:
            logger.error(f"SEC 13F fetch failed for CIK {cik}: {e}")
            return []
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class FMPCompanyProfileTool:
    """Get company profile from Financial Modeling Prep."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or FMP_API_KEY
        self.base_url = FMP_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_profile(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get company profile by ticker symbol.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Company profile dictionary or None
        """
        await self._ensure_client()
        
        url = f"{self.base_url}/api/v3/profile/{symbol}"
        params = {"apikey": self.api_key}
        
        try:
            resp = await self.client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            return data[0] if isinstance(data, list) and data else data
        except Exception as e:
            logger.error(f"FMP profile fetch failed for {symbol}: {e}")
            return None
    
    async def get_profile_by_cik(self, cik: str) -> Optional[Dict[str, Any]]:
        """
        Get company profile by CIK.
        
        Args:
            cik: Central Index Key
            
        Returns:
            Company profile dictionary or None
        """
        await self._ensure_client()
        
        url = f"{self.base_url}/stable/profile-cik"
        params = {"cik": cik, "apikey": self.api_key}
        
        try:
            resp = await self.client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            return data[0] if isinstance(data, list) and data else data
        except Exception as e:
            logger.error(f"FMP profile fetch failed for CIK {cik}: {e}")
            return None
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class FMP13FAUMTool:
    """Get 13F AUM data from Financial Modeling Prep."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or FMP_API_KEY
        self.base_url = FMP_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_13f_holdings(self, cik: str, date: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get 13F holdings for a CIK.
        
        Args:
            cik: Central Index Key
            date: Optional date in YYYY-MM-DD format
            
        Returns:
            List of holdings
        """
        await self._ensure_client()
        
        url = f"{self.base_url}/api/v3/form-thirteen/{cik}"
        params = {"apikey": self.api_key}
        if date:
            params["date"] = date
        
        try:
            resp = await self.client.get(url, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"FMP 13F fetch failed for CIK {cik}: {e}")
            return []
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()


class FMPKeyExecutivesTool:
    """Get key executives from Financial Modeling Prep."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or FMP_API_KEY
        self.base_url = FMP_BASE_URL
        self.client: Optional[httpx.AsyncClient] = None
    
    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if not self.client:
            self.client = httpx.AsyncClient(timeout=60.0)
    
    async def get_executives(self, symbol: str) -> List[Dict[str, Any]]:
        """
        Get key executives for a company.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            List of executive dictionaries
        """
        await self._ensure_client()
        
        url = f"{self.base_url}/api/v3/key-executives/{symbol}"
        params = {"apikey": self.api_key}
        
        try:
            resp = await self.client.get(url, params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"FMP executives fetch failed for {symbol}: {e}")
            return []
    
    async def close(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()
