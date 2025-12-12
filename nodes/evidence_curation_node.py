"""
Evidence Curation Node - Stage 4 of the workflow.
"""
from nodes.base_node import BaseNode
from graph.graph_state import GraphState
from settings import logger
from typing import Dict, Any, List
from collections import defaultdict


class EvidenceCurationNode(BaseNode):
    """
    Stage 4: Evidence Curation
    
    Deduplicates and ranks evidence collected from parallel research agents.
    Organizes evidence by section and applies quality scoring.
    """
    
    def __init__(self):
        pass
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute evidence curation.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with curated_evidence
        """
        try:
            logger.info("Evidence Curation: Starting curation process")
            
            # Collect all evidence from parallel agents
            all_evidence = []
            all_evidence.extend(state.get("fundamentals_data", []))
            all_evidence.extend(state.get("leadership_data", []))
            all_evidence.extend(state.get("aum_data", []))
            all_evidence.extend(state.get("founding_story_data", []))
            all_evidence.extend(state.get("outlook_data", []))
            all_evidence.extend(state.get("career_culture_data", []))
            
            logger.info(f"Evidence Curation: Processing {len(all_evidence)} total evidence items")
            
            # Deduplicate by content similarity (simple version)
            deduplicated = self._deduplicate_evidence(all_evidence)
            
            # Rank by quality and recency
            ranked = self._rank_evidence(deduplicated)
            
            # Organize by data tag / section
            curated_evidence = self._organize_by_section(ranked)
            
            logger.info(f"Evidence Curation: Curated into {len(curated_evidence)} sections")
            
            return {
                "curated_evidence": curated_evidence
            }
            
        except Exception as e:
            logger.error(f"Evidence Curation failed: {e}", exc_info=True)
            return {
                "curated_evidence": {},
                "errors": [f"Evidence Curation error: {str(e)}"]
            }
    
    def _deduplicate_evidence(self, evidence_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deduplicate evidence by content.
        Simple version: exact content match.
        """
        seen_content = set()
        deduplicated = []
        
        for item in evidence_list:
            content = item.get("content", "")
            if content and content not in seen_content:
                seen_content.add(content)
                deduplicated.append(item)
        
        return deduplicated
    
    def _rank_evidence(self, evidence_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank evidence by precedence level and quality score.
        Lower precedence_level = higher priority (1 > 2 > 3)
        """
        return sorted(
            evidence_list,
            key=lambda x: (
                x.get("precedence_level", 3),  # Primary sort: precedence
                -x.get("quality_score", 0.5)    # Secondary sort: quality (descending)
            )
        )
    
    def _organize_by_section(self, evidence_list: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Organize evidence by data tag / section.
        """
        organized = defaultdict(list)
        
        for item in evidence_list:
            data_tag = item.get("data_tag", "misc")
            organized[data_tag].append(item)
        
        return dict(organized)
