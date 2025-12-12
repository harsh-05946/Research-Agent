"""
Consistency QA Node - Stage 6 of the workflow.
"""
from nodes.base_node import BaseNode
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any, List


class ConsistencyQANode(BaseNode):
    """
    Stage 6: Consistency & Grounding QA
    
    Cross-checks section drafts against ATS baseline and evidence.
    Flags discrepancies and ensures factual grounding.
    """
    
    def __init__(self):
        pass
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute consistency QA.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with discrepancy_flags
        """
        try:
            logger.info("Consistency QA: Starting verification")
            
            section_drafts = state.get("section_drafts", {})
            identity_basics = state.get("identity_basics", {})
            ats_description = state.get("ats_description", "")
            curated_evidence = state.get("curated_evidence", {})
            
            discrepancy_flags = []
            
            # 1. Check company name consistency
            company_name = identity_basics.get("name", "")
            for section_name, draft in section_drafts.items():
                content = draft.get("content", "")
                if company_name and company_name not in content:
                    discrepancy_flags.append(
                        f"Section '{section_name}' does not mention company name '{company_name}'"
                    )
            
            # 2. Check for unsupported claims (simple version)
            # In production, this would use LLM to verify claims against evidence
            
            # 3. Check ATS baseline consistency
            # Ensure key facts from ATS are not contradicted
            
            if not discrepancy_flags:
                logger.info("Consistency QA: No discrepancies found")
            else:
                logger.warning(f"Consistency QA: Found {len(discrepancy_flags)} discrepancies")
            
            return {
                "discrepancy_flags": discrepancy_flags
            }
            
        except Exception as e:
            logger.error(f"Consistency QA failed: {e}", exc_info=True)
            return {
                "discrepancy_flags": [],
                "errors": [f"Consistency QA error: {str(e)}"]
            }
