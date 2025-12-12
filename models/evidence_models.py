"""
Evidence and source data models.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class EvidenceItem(BaseModel):
    """A single piece of evidence from a source."""
    source: str  # e.g., "With Intelligence", "Tavily", "SEC"
    source_type: str  # 'with_intelligence', 'tavily', 'sec', 'fmp', 'proapis'
    content: str
    data_tag: str  # e.g., "fundamentals_data", "leadership_data"
    timestamp: Optional[datetime] = None
    quality_score: float = Field(default=0.5, ge=0, le=1)
    url: Optional[str] = None
    precedence_level: int = Field(default=3, ge=1, le=3)  # 1=highest, 3=lowest
    

class CuratedEvidence(BaseModel):
    """Curated evidence organized by section."""
    section: str
    evidence_items: List[EvidenceItem]
    total_sources: int = 0
    avg_quality_score: float = 0.0


class SectionDraft(BaseModel):
    """A drafted section with metadata."""
    section_name: str
    content: str
    confidence: float = Field(ge=0, le=1)
    caveats: List[str] = Field(default_factory=list)
    citations: List[str] = Field(default_factory=list)
    word_count: int = 0
