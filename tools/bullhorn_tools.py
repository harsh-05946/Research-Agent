import aiohttp
import asyncio
import time
from pydantic import BaseModel, Field
from typing import Optional
from settings import logger
from models import BullhornDataModel



class BullhornAuthClass:
    def __init__(self, client_id, client_secret, username, password):
        self.client_id = client_id
        self.client_secret = client_secret
        self.username = username
        self.password = password

        self.rest_token = None
        self.rest_url = None
        self.expires_at = 0

        # Reuse HTTP session
        self.session = aiohttp.ClientSession()

    async def authenticate(self):
        """Authenticate against Bullhorn & fetch tokens."""
        logger.info("Authenticating with Bullhorn...")

        auth_url = "https://auth.bullhornstaffing.com/oauth/token"

        async with self.session.post(
            auth_url,
            data={
                "grant_type": "password",
                "version": "2.0",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "username": self.username,
                "password": self.password,
            },
        ) as resp:
            data = await resp.json()

        if "BhRestToken" not in data:
            raise ValueError(f"Authentication failed: {data}")

        # Correct token fields
        self.rest_token = data["BhRestToken"]
        self.rest_url = data["restUrl"]
        self.expires_at = time.time() + 540  # 9 minutes

        logger.info("Bullhorn authentication successful.")

    async def ensure_token(self):
        """Refresh token automatically if close to expiry."""
        if time.time() >= self.expires_at:
            logger.info("Bullhorn token expired. Refreshing...")
            await self.authenticate()

class BullhornCompanyTool:
    def __init__(self, auth: BullhornAuthClass):
        self.auth = auth

    async def get_company(self, company_id: int) -> BullhornDataModel:
        await self.auth.ensure_token()

        url = f"{self.auth.rest_url}/entity/ClientCorporation/{company_id}?showEditable=true"

        headers = {
            "BhRestToken": self.auth.rest_token
        }

        async with self.auth.session.get(url, headers=headers) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise ValueError(f"HTTP {resp.status}: {text}")

            data = await resp.json()

        if "errorMessage" in data:
            raise ValueError(f"Bullhorn returned error: {data['errorMessage']}")

        company_data = data.get("data", {})
        return BullhornDataModel(**company_data)
