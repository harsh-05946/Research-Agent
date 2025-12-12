import asyncio

from tools import BullhornCompanyTool, BullhornAuthClass
from agents import BullhornCompanyAgent
from settings import (
    BULLHORN_CLIENT_ID,
    BULLHORN_CLIENT_SECRET,
    BULLHORN_USERNAME,
    BULLHORN_PASSWORD,
    logger,
)


async def get_details():
    try:
        
        auth = BullhornAuthClass(
            client_id=BULLHORN_CLIENT_ID,
            client_secret=BULLHORN_CLIENT_SECRET,
            username=BULLHORN_USERNAME,
            password=BULLHORN_PASSWORD
        )
        await auth.authenticate()

        tool = BullhornCompanyTool(auth)
        agent = BullhornCompanyAgent(tool)

        
        company_id = 12345
        result = await agent.run(company_id)

        print("Final Result:", result)

    except Exception as e:
        logger.error(f"Error occurred in get details: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(get_details())
