from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class SupportRequest(BaseModel):
    query: str = Field(..., example="How do I reset my password?")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

class SupportResponse(BaseModel):
    query: str
    category: str
    response: Dict[str, Any]
    latency_ms: float
    status: str = "success"
