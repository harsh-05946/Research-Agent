"""
Identity Resolution Node - Stage 2 of the workflow.
"""
from nodes.base_node import BaseNode
from tools.with_intelligence_tools import WithManagerSearchTool, WithFirmSearchTool
from tools.tavily_tools import TavilyOverviewTool
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any, Optional


class IdentityResolutionNode(BaseNode):
    """
    Stage 2: Identity Resolution & Enrichment
    
    Matches the company to external sources (With Intelligence, SEC, etc.)
    and resolves external IDs and profile URLs.
    """
    
    def __init__(
        self,
        with_manager_search: WithManagerSearchTool,
        with_firm_search: WithFirmSearchTool,
        tavily_overview: TavilyOverviewTool
    ):
        self.with_manager_search = with_manager_search
        self.with_firm_search = with_firm_search
        self.tavily_overview = tavily_overview
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute identity resolution.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with identity_match, external_ids, profile_urls
        """
        try:
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            website = identity_basics.get("website")
            
            logger.info(f"Identity Resolution: Matching {company_name}")
            
            # Initialize result structures
            identity_match = {}
            external_ids = {}
            profile_urls = {"website": website}
            
            # 1. Try With Intelligence manager search
            with_manager_id = await self._search_with_manager(company_name)
            if with_manager_id:
                external_ids["with_manager_id"] = with_manager_id
                identity_match["with_intelligence_matched"] = True
                logger.info(f"Matched to With Intelligence Manager ID: {with_manager_id}")
            
            # 2. Try With Intelligence firm search
            with_firm_id = await self._search_with_firm(company_name)
            if with_firm_id:
                external_ids["with_firm_id"] = with_firm_id
            
            # 3. Search for LinkedIn and other profile URLs via Tavily
            tavily_results = await self.tavily_overview.search_overview(company_name)
            for result in tavily_results:
                url = result.get("url", "")
                if "linkedin.com/company" in url:
                    profile_urls["linkedin"] = url
                elif "crunchbase.com" in url:
                    profile_urls["crunchbase"] = url
            
            # 4. TODO: Resolve CIK and tickers (requires additional logic)
            # For now, placeholder
            external_ids["cik"] = None
            external_ids["tickers"] = []
            
            logger.info(f"Identity Resolution complete: {len(external_ids)} IDs resolved")
            
            return {
                "identity_match": identity_match,
                "external_ids": external_ids,
                "profile_urls": profile_urls
            }
            
        except Exception as e:
            logger.error(f"Identity Resolution failed: {e}", exc_info=True)
            return {
                "identity_match": {},
                "external_ids": {},
                "profile_urls": {},
                "errors": [f"Identity Resolution error: {str(e)}"]
            }
    
    async def _search_with_manager(self, company_name: str) -> Optional[int]:
        """Search With Intelligence for manager ID."""
        try:
            results = await self.with_manager_search.search(company_name, limit=1)
            if results:
                return results[0].get("id")
        except Exception as e:
            logger.warning(f"With Manager search failed: {e}")
        return None
    
    async def _search_with_firm(self, company_name: str) -> Optional[int]:
        """Search With Intelligence for firm ID."""
        try:
            results = await self.with_firm_search.search(company_name, firm_type="manager", limit=1)
            if results:
                return results[0].get("id")
        except Exception as e:
            logger.warning(f"With Firm search failed: {e}")
        return None
