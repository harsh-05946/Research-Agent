"""
Leadership & Executives Research Agent.
"""
from nodes.base_node import BaseNode
from tools.leadership_agent_tools import LeadershipResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class LeadershipResearchAgent(BaseNode):
    """
    Agent: Leadership & Executives Research
    
    Identifies key people - partners, founders, C-suite, portfolio managers.
    Collects: partners, founders, executives, key team members.
    """
    
    def __init__(self, tools: LeadershipResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute leadership research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with leadership_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            profile_urls = state.get("profile_urls", {})
            linkedin_url = profile_urls.get("linkedin")
            
            logger.info(f"Leadership agent researching: {company_name}")
            
            # Gather evidence using tools
            evidence = await self.tools.search_leadership(company_name, linkedin_url)
            
            logger.info(f"Leadership agent found {len(evidence)} evidence items")
            
            return {
                "leadership_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Leadership research failed: {e}", exc_info=True)
            return {
                "leadership_data": [],
                "errors": [f"Leadership research error: {str(e)}"]
            }
