"""
Outlook, Strategy & Aspirations Research Agent.
"""
from nodes.base_node import BaseNode
from tools.outlook_strategy_agent_tools import OutlookStrategyResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class OutlookStrategyResearchAgent(BaseNode):
    """
    Agent: Outlook, Strategy & Aspirations Research
    
    Researches future direction, strategic initiatives, and stated ambitions.
    Collects: fund launches/closures, expansions, pivots, partnerships, goals.
    """
    
    def __init__(self, tools: OutlookStrategyResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute outlook and strategy research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with outlook_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            logger.info(f"Outlook/strategy agent researching: {company_name}")
            
            # Gather evidence using tools
            evidence = await self.tools.search_outlook(company_name)
            
            logger.info(f"Outlook/strategy agent found {len(evidence)} evidence items")
            
            return {
                "outlook_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Outlook/strategy research failed: {e}", exc_info=True)
            return {
                "outlook_data": [],
                "errors": [f"Outlook/strategy research error: {str(e)}"]
            }
