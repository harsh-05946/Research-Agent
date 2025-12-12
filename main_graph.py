"""
Main entry point for running the Company Research Agent Graph.
"""
import asyncio
import os
from dotenv import load_dotenv
from graph.company_research_graph import CompanyResearchGraphBuilder
from settings import logger

# Load environment variables
load_dotenv()

async def main():
    """Run the company research agent."""
    
    # 1. Get Company ID from user or env
    company_id = os.getenv("TEST_COMPANY_ID", "12345")
    if not company_id:
        logger.error("No TEST_COMPANY_ID provided")
        return

    logger.info(f"Starting research for Company ID: {company_id}")
    
    # 2. Build and Compile Graph
    try:
        builder = CompanyResearchGraphBuilder()
        graph = builder.compile()
        logger.info("Graph compiled successfully")
    except Exception as e:
        logger.error(f"Failed to build graph: {e}", exc_info=True)
        return

    # 3. Run Graph
    initial_state = {
        "company_id": int(company_id) if company_id.isdigit() else company_id,
        "identity_basics": {},
        "ats_description": "",
        "identity_match": {},
        "external_ids": {},
        "profile_urls": {},
        "fundamentals_data": [],
        "leadership_data": [],
        "aum_data": [],
        "founding_story_data": [],
        "outlook_data": [],
        "career_culture_data": [],
        "curated_evidence": {},
        "section_drafts": {},
        "discrepancy_flags": [],
        "final_report": "",
        "errors": [],
        "warnings": []
    }
    
    config = {"configurable": {"thread_id": "1"}}
    
    try:
        # Stream events to see progress
        async for event in graph.astream(initial_state, config):
            for node_name, state_update in event.items():
                logger.info(f"Node '{node_name}' completed")
                if "errors" in state_update and state_update["errors"]:
                    logger.error(f"Errors in {node_name}: {state_update['errors']}")
        
        # Get final state
        final_state = await graph.aget_state(config)
        final_report = final_state.values.get("final_report", "No report generated")
        
        # Save report to file
        output_file = f"report_{company_id}.md"
        with open(output_file, "w") as f:
            f.write(final_report)
            
        logger.info(f"Research complete! Report saved to {output_file}")
        print(f"\nReport saved to: {output_file}")
        
    except Exception as e:
        logger.error(f"Graph execution failed: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(main())
