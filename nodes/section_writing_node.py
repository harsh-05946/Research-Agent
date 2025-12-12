"""
Section Writing Node - Stage 5 of the workflow.
"""
from nodes.base_node import BaseNode
from graph.graph_state import GraphState
from settings import logger, LLM_MODEL, LLM_TEMPERATURE
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage


class SectionWritingNode(BaseNode):
    """
    Stage 5: Section Writing
    
    Generates the report sections based on curated evidence.
    Uses LLM to draft each section with specific formatting instructions.
    """
    
    def __init__(self, llm: ChatOpenAI = None):
        self.llm = llm or ChatOpenAI(model=LLM_MODEL, temperature=LLM_TEMPERATURE)
    
    async def execute(self, state: GraphState) -> Dict[str, Any]:
        """
        Execute section writing.
        """
        try:
            logger.info("Section Writing: Starting draft generation")
            
            curated_evidence = state.get("curated_evidence", {})
            identity_basics = state.get("identity_basics", {})
            company_name = identity_basics.get("name", "Unknown Company")
            
            # Define the sections based on user's requested format
            sections = [
                "executive_overview",
                "financial_forensics",
                "strategic_highlights",
                "business_lines",
                "key_leadership",
                "culture_talent"
            ]
            
            section_drafts = {}
            
            for section_name in sections:
                logger.info(f"Writing section: {section_name}")
                draft = await self._write_section(section_name, company_name, curated_evidence)
                section_drafts[section_name] = draft
            
            logger.info(f"Section Writing: Completed {len(section_drafts)} sections")
            
            return {
                "section_drafts": section_drafts
            }
            
        except Exception as e:
            logger.error(f"Section Writing failed: {e}", exc_info=True)
            return {
                "section_drafts": {},
                "errors": [f"Section Writing error: {str(e)}"]
            }
    
    async def _write_section(
        self,
        section_name: str,
        company_name: str,
        curated_evidence: Dict[str, List[Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        Write a single section using LLM with specific prompts.
        """
        # Get relevant evidence
        relevant_evidence = self._get_relevant_evidence(section_name, curated_evidence)
        
        if not relevant_evidence:
            return {
                "content": "No data available.",
                "confidence": 0.0,
                "citations": []
            }
        
        # Build evidence context
        evidence_text = "\n\n".join([
            f"- {item.get('content', '')} (Source: {item.get('source', 'Unknown')})"
            for item in relevant_evidence[:15]  # Increased limit
        ])
        
        # Get specific prompt for this section
        system_prompt, user_prompt = self._get_prompts(section_name, company_name, evidence_text)
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            content = response.content
            
            # Extract citations
            citations = [item.get("url") for item in relevant_evidence if item.get("url")]
            
            return {
                "content": content,
                "confidence": 0.8,  # Placeholder
                "citations": list(set(citations))[:5]
            }
            
        except Exception as e:
            logger.error(f"LLM section writing failed: {e}")
            return {
                "content": f"Error generating {section_name} section.",
                "confidence": 0.0,
                "citations": []
            }

    def _get_prompts(self, section_name: str, company_name: str, evidence_text: str):
        """Get specific prompts for each section type."""
        
        base_system = f"You are a professional intelligence analyst writing a confidential report on {company_name}."
        
        if section_name == "executive_overview":
            user_prompt = f"""Write an 'Executive Overview' for {company_name}.
            
            Format:
            1. A concise paragraph summarizing the company, its history, headquarters, and core mission.
            2. A bulleted list of 5-6 key facts (e.g., Industry, Established, Headquarters, Total Employees, Vision).
            
            Evidence:
            {evidence_text}"""
            
        elif section_name == "financial_forensics":
            user_prompt = f"""Write a 'Financial Forensics' section for {company_name}.
            
            Format:
            1. **Assets Under Management**: specific figures and dates.
            2. **Est. Capital Worth**: Authorized Capital, Paid-up Capital, Total Assets, Net Worth.
            
            Keep it data-heavy and precise.
            
            Evidence:
            {evidence_text}"""
            
        elif section_name == "strategic_highlights":
            user_prompt = f"""Write 'Strategic Highlights' for {company_name}.
            
            Format: A bulleted list of recent financial and operational highlights (Revenue, Profit, EBITDA, Growth rates, Major fundraises).
            
            Evidence:
            {evidence_text}"""
            
        elif section_name == "business_lines":
            user_prompt = f"""Write 'Business Lines' for {company_name}.
            
            Format:
            1. An introductory paragraph describing the ecosystem.
            2. Sub-sections for each major business line. For each, include a status tag (e.g., 'Strong', 'Growth Opportunity') and a description.
            
            Example format:
            ### Mobile Telecommunications
            **Strong**
            Description...
            
            Evidence:
            {evidence_text}"""
            
        elif section_name == "key_leadership":
            user_prompt = f"""Write 'Key Leadership' for {company_name}.
            
            Format:
            1. **Founders**: List names.
            2. **Board of Directors**: List names.
            3. A paragraph describing the leadership structure and key executives.
            
            Evidence:
            {evidence_text}"""
            
        elif section_name == "culture_talent":
            user_prompt = f"""Write 'Culture & Talent' for {company_name}.
            
            Format:
            1. A paragraph on work culture and employee engagement.
            2. **Key Drivers**: Bulleted list of certifications, stats, and initiatives.
            3. **Career Outlook**: A paragraph on hiring trends and opportunities.
            
            Evidence:
            {evidence_text}"""
            
        else:
            user_prompt = f"Write a summary for {section_name} based on:\n{evidence_text}"

        return base_system, user_prompt

    def _get_relevant_evidence(self, section_name: str, curated_evidence: Dict) -> List[Dict]:
        """Map new section names to data tags."""
        section_to_tags = {
            "executive_overview": ["fundamentals_data", "founding_story_data"],
            "financial_forensics": ["aum_data", "funds_aum_data", "public_equity_aum_data"],
            "strategic_highlights": ["outlook_data", "fundamentals_data"],
            "business_lines": ["fundamentals_data", "positioning_data"],
            "key_leadership": ["leadership_data", "founders_data"],
            "culture_talent": ["career_growth_data", "company_culture_data"]
        }
        
        tags = section_to_tags.get(section_name, [])
        evidence = []
        for tag in tags:
            evidence.extend(curated_evidence.get(tag, []))
        return evidence
