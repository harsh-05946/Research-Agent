import os
import logging


# GENERAL CONFIGURATION


LOG_LEVEL = os.getenv("LG_LOG_LEVEL", "INFO")


# API BASE URLS (External Services)


BULLHORN_BASE = os.getenv(
    "BULLHORN_BASE", 
    "https://rest.bullhorn.example.com/rest-services/{corpToken}"
)

WITH_BASE_URL = os.getenv("WITH_BASE_URL", "https://api-pam.pageant.digital/api")
WITH_LOGIN_PATH = os.getenv("WITH_LOGIN_PATH", "/v1/login")
TAVILY_BASE_URL = os.getenv("TAVILY_BASE_URL", "https://api.tavily.com")
SEC_API_BASE_URL = os.getenv("SEC_API_BASE_URL", "https://api.sec-api.io")
FMP_BASE_URL = os.getenv("FMP_BASE_URL", "https://financialmodelingprep.com")
PROAPIS_BASE_URL = os.getenv("PROAPIS_BASE_URL", "https://api.proapis.com/iscraper/v4")


# API KEYS 

# Bullhorn Keys
BULLHORN_CLIENT_ID = os.getenv("BULLHORN_CLIENT_ID", "id")
BULLHORN_CLIENT_SECRET = os.getenv("BULLHORN_CLIENT_SECRET", "secret")
BULLHORN_USERNAME = os.getenv("BULLHORN_USERNAME", "username")
BULLHORN_PASSWORD = os.getenv("BULLHORN_PASSWORD", "password")

# With Intelligence
WITH_USERNAME = os.getenv("WITH_USERNAME", "")
WITH_PASSWORD = os.getenv("WITH_PASSWORD", "")
WITH_X_TOKEN = os.getenv("WITH_X_TOKEN", "")
WITH_X_API_KEY = os.getenv("WITH_X_API_KEY", "")
WITH_WEBSITE_HEADER = os.getenv("WITH_WEBSITE_HEADER", "hedgemap")

# Tavily
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# Financial APIs
SEC_API_KEY = os.getenv("SEC_API_KEY", "")
FMP_API_KEY = os.getenv("FMP_API_KEY", "")

# ProAPIs
PROAPIS_API_KEY = os.getenv("PROAPIS_API_KEY", "")


# LLM CONFIGURATION

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))


# LOGGING SETUP

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)

logger = logging.getLogger("langgraph_agent")

