"""
Graph state definition for the company research workflow.
"""
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from operator import add


class GraphState(TypedDict):
    """
    State that flows through the company research graph.
    
    Fields are updated by nodes as the workflow progresses through
    7 stages: ATS Grounding → Identity Resolution → Topic Research (parallel) →
    Evidence Curation → Section Writing → Consistency QA → Final Assembly
    """
    
    # Input
    company_id: int
    
    # Stage 1: ATS Grounding
    identity_basics: Optional[Dict[str, Any]]
    ats_description: Optional[str]
    
    # Stage 2: Identity Resolution
    identity_match: Optional[Dict[str, Any]]
    external_ids: Optional[Dict[str, Any]]
    profile_urls: Optional[Dict[str, Any]]
    
    # Stage 3: Topic Research (parallel agents with add reducer)
    # operator.add concatenates lists from parallel nodes
    fundamentals_data: Annotated[List[Dict[str, Any]], add]
    leadership_data: Annotated[List[Dict[str, Any]], add]
    aum_data: Annotated[List[Dict[str, Any]], add]
    founding_story_data: Annotated[List[Dict[str, Any]], add]
    outlook_data: Annotated[List[Dict[str, Any]], add]
    career_culture_data: Annotated[List[Dict[str, Any]], add]
    
    # Stage 4: Evidence Curation
    curated_evidence: Optional[Dict[str, List[Dict[str, Any]]]]
    
    # Stage 5: Section Writing
    section_drafts: Optional[Dict[str, Dict[str, Any]]]
    
    # Stage 6: Consistency QA
    discrepancy_flags: Annotated[List[str], add]
    
    # Stage 7: Final Assembly
    final_report: Optional[str]
    
    # Metadata (accumulated throughout)
    errors: Annotated[List[str], add]
    warnings: Annotated[List[str], add]
