"""
Base node class for all graph nodes.
"""
from abc import ABC, abstractmethod
from graph.graph_state import GraphState


class BaseNode(ABC):
    """
    Abstract base class for all nodes in the company research graph.
    
    All nodes must implement the execute method which takes the current
    state and returns an updated state dictionary.
    """
    
    @abstractmethod
    async def execute(self, state: GraphState) -> dict:
        """
        Execute the node's logic and return state updates.
        
        Args:
            state: Current graph state
            
        Returns:
            Dictionary with state updates to merge into the graph state
        """
        pass
