"""
ATS Grounding Node - Stage 1 of the workflow.
"""
from nodes.base_node import BaseNode
from agents.bullhorn_agents import BullhornAgent
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class ATSGroundingNode(BaseNode):
    """
    Stage 1: ATS Grounding
    
    Extracts company identity from Bullhorn ATS using the Bullhorn Agent.
    Establishes the baseline company information.
    """
    
    def __init__(self, bullhorn_agent: BullhornAgent):
        self.bullhorn_agent = bullhorn_agent
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute ATS grounding.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with identity_basics and ats_description
        """
        try:
            company_id = state.get("company_id")
            if not company_id:
                return {
                    "errors": ["No company_id provided in state"]
                }
            
            logger.info(f"ATS Grounding: Fetching company {company_id} from Bullhorn")
            
            # Use Bullhorn agent to fetch company data
            company_data = await self.bullhorn_agent.get_company_details(company_id)
            
            # Parse identity basics
            identity_basics = {
                "company_id": company_data.id,
                "name": company_data.name,
                "website": company_data.companyUrl,
                "industry": company_data.industry,
                "description": company_data.description,
                "address": company_data.address,
                "phone": company_data.phone,
            }
            
            ats_description = company_data.description or ""
            
            logger.info(f"ATS Grounding: Successfully loaded {company_data.name}")
            
            return {
                "identity_basics": identity_basics,
                "ats_description": ats_description
            }
            
        except Exception as e:
            logger.error(f"ATS Grounding failed: {e}", exc_info=True)
            return {
                "errors": [f"ATS Grounding error: {str(e)}"]
            }
