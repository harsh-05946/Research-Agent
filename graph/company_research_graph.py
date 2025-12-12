"""
Company Research Graph Orchestration.
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from graph.graph_state import GraphState
from settings import (
    BULLHORN_CLIENT_ID, BULLHORN_CLIENT_SECRET, BULLHORN_USERNAME, BULLHORN_PASSWORD,
    WITH_USERNAME, WITH_PASSWORD, WITH_X_TOKEN, WITH_X_API_KEY,
    TAVILY_API_KEY, SEC_API_KEY, FMP_API_KEY, PROAPIS_API_KEY
)

# Import Nodes
from nodes.ats_grounding_node import ATSGroundingNode
from nodes.identity_resolution_node import IdentityResolutionNode
from nodes.evidence_curation_node import EvidenceCurationNode
from nodes.section_writing_node import SectionWritingNode
from nodes.consistency_qa_node import ConsistencyQANode
from nodes.final_assembly_node import FinalAssemblyNode

# Import Agents
from agents.bullhorn_agents import BullhornAgent
from agents.fundamentals_agent import FundamentalsResearchAgent
from agents.leadership_agent import LeadershipResearchAgent
from agents.financial_capacity_agent import FinancialCapacityResearchAgent
from agents.founding_story_agent import FoundingStoryResearchAgent
from agents.outlook_strategy_agent import OutlookStrategyResearchAgent
from agents.culture_career_agent import CultureCareerResearchAgent

# Import Tools
from tools.bullhorn_tools import BullhornAuthClass, BullhornCompanyTool
from tools.with_intelligence_tools import (
    WithAuthHandler, WithFirmSearchTool, WithManagerSearchTool, WithManagerAUMTool, WithFundsTool
)
from tools.tavily_tools import (
    TavilyOverviewTool, TavilyLeadershipTool, TavilyAUMTool, TavilyStrategyNewsTool, TavilyCultureReviewsTool
)
from tools.financial_tools import (
    SEC13FTool, FMPCompanyProfileTool, FMP13FAUMTool, FMPKeyExecutivesTool
)
from tools.proapis_tools import (
    ProAPIsAuthHandler, ProAPIsCompanySearchTool, ProAPIsPeopleSearchTool
)

# Import Agent-Specific Tool Collections
from tools.fundamentals_agent_tools import FundamentalsResearchTools
from tools.leadership_agent_tools import LeadershipResearchTools
from tools.financial_capacity_agent_tools import FinancialCapacityResearchTools
from tools.founding_story_agent_tools import FoundingStoryResearchTools
from tools.outlook_strategy_agent_tools import OutlookStrategyResearchTools
from tools.culture_career_agent_tools import CultureCareerResearchTools


class CompanyResearchGraphBuilder:
    """Builder for the Company Research Graph."""
    
    def __init__(self):
        self.workflow = StateGraph(GraphState)
        self._initialize_tools()
        self._initialize_nodes()
        self._build_graph()
    
    def _initialize_tools(self):
        """Initialize all tools and authentication handlers."""
        # 1. Bullhorn
        self.bh_auth = BullhornAuthClass(
            BULLHORN_CLIENT_ID, BULLHORN_CLIENT_SECRET, BULLHORN_USERNAME, BULLHORN_PASSWORD
        )
        self.bh_tool = BullhornCompanyTool(self.bh_auth)
        
        # 2. With Intelligence
        self.with_auth = WithAuthHandler()
        self.with_firm_search = WithFirmSearchTool(self.with_auth)
        self.with_manager_search = WithManagerSearchTool(self.with_auth)
        self.with_aum = WithManagerAUMTool(self.with_auth)
        self.with_funds = WithFundsTool(self.with_auth)
        
        # 3. Tavily
        self.tavily_overview = TavilyOverviewTool(TAVILY_API_KEY)
        self.tavily_leadership = TavilyLeadershipTool(TAVILY_API_KEY)
        self.tavily_aum = TavilyAUMTool(TAVILY_API_KEY)
        self.tavily_strategy = TavilyStrategyNewsTool(TAVILY_API_KEY)
        self.tavily_culture = TavilyCultureReviewsTool(TAVILY_API_KEY)
        
        # 4. Financial
        self.sec_13f = SEC13FTool(SEC_API_KEY)
        self.fmp_profile = FMPCompanyProfileTool(FMP_API_KEY)
        self.fmp_13f = FMP13FAUMTool(FMP_API_KEY)
        self.fmp_execs = FMPKeyExecutivesTool(FMP_API_KEY)
        
        # 5. ProAPIs
        self.proapis_auth = ProAPIsAuthHandler(PROAPIS_API_KEY)
        self.proapis_company = ProAPIsCompanySearchTool(self.proapis_auth)
        self.proapis_people = ProAPIsPeopleSearchTool(self.proapis_auth)
        
        # --- Agent-Specific Tool Collections ---
        
        self.fundamentals_tools = FundamentalsResearchTools(
            self.tavily_overview, self.tavily_strategy
        )
        
        self.leadership_tools = LeadershipResearchTools(
            self.proapis_people, self.tavily_leadership
        )
        
        self.financial_capacity_tools = FinancialCapacityResearchTools(
            self.with_aum, self.tavily_aum, self.sec_13f, self.fmp_13f
        )
        
        self.founding_story_tools = FoundingStoryResearchTools(
            self.tavily_overview, self.tavily_strategy, self.proapis_people
        )
        
        self.outlook_strategy_tools = OutlookStrategyResearchTools(
            self.tavily_strategy
        )
        
        self.culture_career_tools = CultureCareerResearchTools(
            self.tavily_culture, self.tavily_overview, self.proapis_people
        )

    def _initialize_nodes(self):
        """Initialize all graph nodes and agents."""
        # Agents
        self.bullhorn_agent = BullhornAgent(self.bh_tool)
        
        self.fundamentals_agent = FundamentalsResearchAgent(self.fundamentals_tools)
        self.leadership_agent = LeadershipResearchAgent(self.leadership_tools)
        self.financial_capacity_agent = FinancialCapacityResearchAgent(self.financial_capacity_tools)
        self.founding_story_agent = FoundingStoryResearchAgent(self.founding_story_tools)
        self.outlook_strategy_agent = OutlookStrategyResearchAgent(self.outlook_strategy_tools)
        self.culture_career_agent = CultureCareerResearchAgent(self.culture_career_tools)
        
        # Workflow Nodes
        self.ats_grounding_node = ATSGroundingNode(self.bullhorn_agent)
        self.identity_resolution_node = IdentityResolutionNode(
            self.with_manager_search, self.with_firm_search, self.tavily_overview
        )
        self.evidence_curation_node = EvidenceCurationNode()
        self.section_writing_node = SectionWritingNode()  # Uses default ChatOpenAI
        self.consistency_qa_node = ConsistencyQANode()
        self.final_assembly_node = FinalAssemblyNode()

    def _build_graph(self):
        """Build the LangGraph structure."""
        
        # Add Nodes
        self.workflow.add_node("ats_grounding", self.ats_grounding_node.execute)
        self.workflow.add_node("identity_resolution", self.identity_resolution_node.execute)
        
        # Parallel Research Nodes
        self.workflow.add_node("research_fundamentals", self.fundamentals_agent.execute)
        self.workflow.add_node("research_leadership", self.leadership_agent.execute)
        self.workflow.add_node("research_financial", self.financial_capacity_agent.execute)
        self.workflow.add_node("research_founding", self.founding_story_agent.execute)
        self.workflow.add_node("research_outlook", self.outlook_strategy_agent.execute)
        self.workflow.add_node("research_culture", self.culture_career_agent.execute)
        
        self.workflow.add_node("evidence_curation", self.evidence_curation_node.execute)
        self.workflow.add_node("section_writing", self.section_writing_node.execute)
        self.workflow.add_node("consistency_qa", self.consistency_qa_node.execute)
        self.workflow.add_node("final_assembly", self.final_assembly_node.execute)
        
        # Define Edges
        
        # Start -> ATS Grounding
        self.workflow.set_entry_point("ats_grounding")
        
        # ATS Grounding -> Identity Resolution
        self.workflow.add_edge("ats_grounding", "identity_resolution")
        
        # Identity Resolution -> Parallel Research Agents
        # Fan-out
        self.workflow.add_edge("identity_resolution", "research_fundamentals")
        self.workflow.add_edge("identity_resolution", "research_leadership")
        self.workflow.add_edge("identity_resolution", "research_financial")
        self.workflow.add_edge("identity_resolution", "research_founding")
        self.workflow.add_edge("identity_resolution", "research_outlook")
        self.workflow.add_edge("identity_resolution", "research_culture")
        
        # Parallel Agents -> Evidence Curation
        # Fan-in
        self.workflow.add_edge("research_fundamentals", "evidence_curation")
        self.workflow.add_edge("research_leadership", "evidence_curation")
        self.workflow.add_edge("research_financial", "evidence_curation")
        self.workflow.add_edge("research_founding", "evidence_curation")
        self.workflow.add_edge("research_outlook", "evidence_curation")
        self.workflow.add_edge("research_culture", "evidence_curation")
        
        # Evidence Curation -> Section Writing
        self.workflow.add_edge("evidence_curation", "section_writing")
        
        # Section Writing -> Consistency QA
        self.workflow.add_edge("section_writing", "consistency_qa")
        
        # Consistency QA -> Final Assembly
        self.workflow.add_edge("consistency_qa", "final_assembly")
        
        # Final Assembly -> End
        self.workflow.add_edge("final_assembly", END)

    def compile(self):
        """Compile the graph."""
        memory = MemorySaver()
        return self.workflow.compile(checkpointer=memory)
