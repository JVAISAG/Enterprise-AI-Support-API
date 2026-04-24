from typing import TypedDict, Optional, Dict, Any

class AgentState(TypedDict):
    query: str
    embedding: Optional[list[float]]
    category: Optional[str]  # policy, action, escalate, cached
    response: Optional[Dict[str, Any]]
    latency_ms: Optional[float]
    metadata: Dict[str, Any]
