"""
Culture & Career Growth Research Agent.
"""
from nodes.base_node import BaseNode
from tools.culture_career_agent_tools import CultureCareerResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class CultureCareerResearchAgent(BaseNode):
    """
    Agent: Culture & Career Growth Research
    
    Understands workplace culture, values, and career development opportunities.
    Collects: company values, career paths, team structures, reviews, hiring info.
    """
    
    def __init__(self, tools: CultureCareerResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute culture and career research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with career_culture_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            logger.info(f"Culture/career agent researching: {company_name}")
            
            # Gather evidence using tools
            evidence = await self.tools.search_culture(company_name)
            
            logger.info(f"Culture/career agent found {len(evidence)} evidence items")
            
            return {
                "career_culture_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Culture/career research failed: {e}", exc_info=True)
            return {
                "career_culture_data": [],
                "errors": [f"Culture/career research error: {str(e)}"]
            }
