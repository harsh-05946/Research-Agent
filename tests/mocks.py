"""
Mock implementations of API tools for testing.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime

# Mock Data
MOCK_COMPANY = {
    "id": 12345,
    "name": "Acme Capital Partners",
    "companyUrl": "https://www.acmecapital.com",
    "industry": "Venture Capital",
    "description": "Acme Capital Partners is a leading venture capital firm focused on early-stage technology companies.",
    "address": {"city": "San Francisco", "state": "CA"},
    "phone": "555-0123"
}

MOCK_WITH_MANAGER = {
    "id": 9876,
    "name": "Acme Capital Partners",
    "type": "manager"
}

MOCK_WITH_AUM = [
    {
        "aum": 500000000,
        "currency": "USD",
        "as_of": "2024-01-01"
    },
    {
        "aum": 450000000,
        "currency": "USD",
        "as_of": "2023-01-01"
    }
]

# --- Mock Classes ---

class MockBullhornCompanyTool:
    def __init__(self, auth=None):
        pass
    
    async def get_company(self, company_id: int):
        # Return an object with attributes matching BullhornDataModel
        class MockCompanyData:
            def __init__(self, data):
                self.id = data["id"]
                self.name = data["name"]
                self.companyUrl = data["companyUrl"]
                self.industry = data["industry"]
                self.description = data["description"]
                self.address = data["address"]
                self.phone = data["phone"]
        return MockCompanyData(MOCK_COMPANY)

class MockWithFirmSearchTool:
    def __init__(self, auth=None):
        pass
    async def search(self, keyword, firm_type="manager", limit=5):
        return [MOCK_WITH_MANAGER]

class MockWithManagerSearchTool:
    def __init__(self, auth=None):
        pass
    async def search(self, name, limit=5):
        return [MOCK_WITH_MANAGER]

class MockWithManagerAUMTool:
    def __init__(self, auth=None):
        pass
    async def get_aums(self, manager_id, entity_type=2, limit=100):
        return MOCK_WITH_AUM

class MockWithFundsTool:
    def __init__(self, auth=None):
        pass
    async def get_funds(self, manager_id=None, limit=100):
        return [{"id": 1, "name": "Acme Fund I"}, {"id": 2, "name": "Acme Fund II"}]

class MockTavilyTool:
    def __init__(self, api_key=None):
        pass
    
    async def search(self, query, **kwargs):
        return [
            {
                "url": "https://example.com/news",
                "content": f"Mock search result for: {query}. Acme Capital is doing great things.",
                "score": 0.9
            }
        ]
    
    async def search_overview(self, company_name):
        return await self.search(f"{company_name} overview")
        
    async def search_leadership(self, company_name):
        return await self.search(f"{company_name} leadership")
        
    async def search_aum(self, company_name):
        return await self.search(f"{company_name} AUM")
        
    async def search_strategy(self, company_name, time_range=None):
        return await self.search(f"{company_name} strategy")
        
    async def search_news(self, company_name, time_range=None):
        return await self.search(f"{company_name} news")
        
    async def search_culture(self, company_name):
        return await self.search(f"{company_name} culture")
    
    async def close(self):
        pass

class MockSEC13FTool:
    def __init__(self, api_key=None):
        pass
    async def get_filings(self, cik):
        return []
    async def close(self):
        pass

class MockFMPTools:
    def __init__(self, api_key=None):
        pass
    async def get_profile(self, symbol):
        return {"symbol": symbol, "companyName": "Acme Corp"}
    async def get_13f_holdings(self, cik, date=None):
        return [{"value": 100000000}]
    async def get_executives(self, symbol):
        return [{"name": "John Doe", "title": "CEO"}]
    async def close(self):
        pass

class MockProAPIsTool:
    def __init__(self, auth=None):
        pass
    async def search(self, **kwargs):
        return [
            {
                "name": "Jane Smith",
                "title": "Partner",
                "profile_url": "https://linkedin.com/in/janesmith"
            }
        ]
