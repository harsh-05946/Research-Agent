from pydantic import BaseModel, Field
from typing import Optional


class BullhornDataModel(BaseModel):
    id: int
    name: Optional[str] = None
    companyUrl: Optional[str] = None
    status: Optional[str] = None
    address: Optional[dict] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None
    customText1: Optional[str] = None
    customText2: Optional[str] = None