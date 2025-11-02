
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any

class SearchHistoryBase(BaseModel):
    query: str
    search_type: str
    category: Optional[str] = None

class SearchHistoryCreate(SearchHistoryBase):
    results: Dict[str, Any]

class SearchHistoryResponse(SearchHistoryBase):
    id: int
    user_id: int
    results: Dict[str, Any]
    created_at: datetime
    
    class Config:
        from_attributes = True
