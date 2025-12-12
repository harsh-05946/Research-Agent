"""
Founding Story Research Agent.
"""
from nodes.base_node import BaseNode
from tools.founding_story_agent_tools import FoundingStoryResearchTools
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any


class FoundingStoryResearchAgent(BaseNode):
    """
    Agent: Founding Story Research
    
    Uncovers the origin story - who founded it, when, where, and why.
    Collects: founder names, founding year, founding location, motivation/vision.
    """
    
    def __init__(self, tools: FoundingStoryResearchTools):
        self.tools = tools
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute founding story research.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with founding_story_data
        """
        try:
            # Extract context from state
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            logger.info(f"Founding story agent researching: {company_name}")
            
            # Gather evidence using tools
            evidence = await self.tools.search_founding_story(company_name)
            
            logger.info(f"Founding story agent found {len(evidence)} evidence items")
            
            return {
                "founding_story_data": evidence
            }
            
        except Exception as e:
            logger.error(f"Founding story research failed: {e}", exc_info=True)
            return {
                "founding_story_data": [],
                "errors": [f"Founding story research error: {str(e)}"]
            }
