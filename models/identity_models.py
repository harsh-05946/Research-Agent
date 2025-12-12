"""
Identity and enrichment data models.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class IdentityBasics(BaseModel):
    """Basic company identity from ATS."""
    company_id: int
    name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    founded: Optional[str] = None
    linkedin: Optional[str] = None
    address: Optional[dict] = None
    phone: Optional[str] = None


class IdentityMatch(BaseModel):
    """Identity matching results from external sources."""
    canonical_name: str
    confidence: float = Field(ge=0, le=1)
    source: str  # 'with_intelligence', 'tavily', 'proapis'
    matched_at: Optional[str] = None


class ExternalIDs(BaseModel):
    """External identifiers for the company."""
    with_manager_id: Optional[int] = None
    with_firm_id: Optional[int] = None
    cik: Optional[str] = None
    tickers: List[str] = Field(default_factory=list)


class ProfileURLs(BaseModel):
    """Company profile URLs from various sources."""
    website: Optional[str] = None
    linkedin: Optional[str] = None
    crunchbase: Optional[str] = None
    other: dict = Field(default_factory=dict)
