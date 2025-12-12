"""
Final report data models.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ReportMetadata(BaseModel):
    """Metadata about report generation."""
    total_sources: int = 0
    api_calls_made: int = 0
    execution_time_seconds: float = 0.0
    generated_at: datetime = Field(default_factory=datetime.now)
    warnings_count: int = 0
    errors_count: int = 0


class CompanyReport(BaseModel):
    """Complete company research report."""
    company_id: int
    company_name: str
    generated_at: datetime = Field(default_factory=datetime.now)
    sections: Dict[str, str]  # section_name -> markdown content
    sources_used: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    metadata: Optional[ReportMetadata] = None
