"""
Financial Capacity & AUM Research Agent.
"""
from nodes.base_node import BaseNode
from tools.financial_capacity_agent_tools import FinancialCapacityResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class FinancialCapacityResearchAgent(BaseNode):
    """
    Agent: Financial Capacity & AUM Research
    
    Determines assets under management with proper sourcing and precedence.
    Collects: manager-level AUM, fund-level AUM, 13F equity AUM.
    
    Source precedence: With Intelligence > SEC/FMP 13F > Web mentions
    """
    
    def __init__(self, tools: FinancialCapacityResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute financial capacity research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with aum_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            external_ids = state.get("external_ids", {})
            manager_id = external_ids.get("with_manager_id")
            cik = external_ids.get("cik")
            
            logger.info(f"Financial capacity agent researching: {company_name}")
            logger.info(f"  Manager ID: {manager_id}, CIK: {cik}")
            
            # Gather evidence using tools with source precedence
            evidence = await self.tools.search_aum(manager_id, cik, company_name)
            
            logger.info(f"Financial capacity agent found {len(evidence)} evidence items")
            
            return {
                "aum_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Financial capacity research failed: {e}", exc_info=True)
            return {
                "aum_data": [],
                "errors": [f"Financial capacity research error: {str(e)}"]
            }
