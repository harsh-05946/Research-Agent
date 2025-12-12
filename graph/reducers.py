"""
State reducers for the company research graph.

Note: For list accumulation, we use operator.add (built-in LangGraph reducer).
This file contains only custom reducers needed for special cases.
"""
from typing import Dict, Any, Optional


def merge_dict_reducer(existing: Optional[Dict], new: Optional[Dict]) -> Dict:
    """
    Reducer that merges dictionaries, with new values overriding existing.
    Used for section drafts and curated evidence where we want to merge
    dictionaries from different nodes.
    
    Args:
        existing: Existing dictionary in state
        new: New dictionary to merge
        
    Returns:
        Merged dictionary
    """
    if existing is None:
        existing = {}
    if new is None:
        new = {}
    return {**existing, **new}
