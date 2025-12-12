"""
Fundamentals & Market Positioning Research Agent.
"""
from nodes.base_node import BaseNode
from tools.fundamentals_agent_tools import FundamentalsResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class FundamentalsResearchAgent(BaseNode):
    """
    Agent: Fundamentals & Market Positioning Research
    
    Researches what the firm does, how it positions itself, and its market significance.
    Collects: strategies, asset classes, regions, client types, notable themes.
    """
    
    def __init__(self, tools: FundamentalsResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute fundamentals research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with fundamentals_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            # Get With Intelligence data if available
            identity_match = state.get("identity_match", {})
            with_data = identity_match.get("with_intelligence_data", {})
            
            logger.info(f"Fundamentals agent researching: {company_name}")
            
            # Gather evidence using tools
            evidence = await self.tools.search_fundamentals(company_name, with_data)
            
            logger.info(f"Fundamentals agent found {len(evidence)} evidence items")
            
            return {
                "fundamentals_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Fundamentals research failed: {e}", exc_info=True)
            return {
                "fundamentals_data": [],
                "errors": [f"Fundamentals research error: {str(e)}"]
            }
