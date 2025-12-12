"""
Bullhorn ATS Agent - Fetches company details by ID.
"""
from nodes.base_node import BaseNode
from tools.bullhorn_tools import BullhornCompanyTool
from models.bullhorn_model import BullhornDataModel
from graph.graph_state import GraphState


class BullhornAgent(BaseNode):
    """
    Agent to fetch company details from Bullhorn ATS by company ID.
    Used by the ATS Grounding Node.
    """

    def __init__(self, bullhorn_tool: BullhornCompanyTool):
        self.tool = bullhorn_tool

    async def get_company_details(self, company_id: int) -> BullhornDataModel:
        """
        Fetch company details by ID.
        
        Args:
            company_id: Bullhorn ClientCorporation ID
            
        Returns:
            BullhornDataModel with company data
        """
        return await self.tool.get_company(company_id)
    
    async def execute(self, state: GraphState) -> dict:
        """
        Execute method required by BaseNode.
        Fetches company data and returns it in state format.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with company data
        """
        company_id = state.get("company_id")
        if not company_id:
            return {
                "errors": ["No company_id provided in state"]
            }
        
        try:
            company_data = await self.get_company_details(company_id)
            return {
                "identity_basics": {
                    "company_id": company_data.id,
                    "name": company_data.name,
                    "website": company_data.companyUrl,
                    "industry": company_data.industry,
                    "description": company_data.description,
                },
                "ats_description": company_data.description or ""
            }
        except Exception as e:
            return {
                "errors": [f"Bullhorn agent error: {str(e)}"]
            }
