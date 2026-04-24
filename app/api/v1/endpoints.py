from fastapi import APIRouter, HTTPException
from app.models.domain import SupportRequest, SupportResponse
from app.agents.graph import agent_graph
from app.agents.state import AgentState
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/ask", response_model=SupportResponse)
async def ask_support(request: SupportRequest):
    """
    Triggers the LangGraph workflow to handle a support query.
    """
    try:
        # Initialize the state
        initial_state: AgentState = {
            "query": request.query,
            "embedding": None,
            "category": None,
            "response": None,
            "latency_ms": 0.0,
            "metadata": request.metadata or {}
        }
        
        # Run the graph
        final_state = await agent_graph.ainvoke(initial_state)
        
        return SupportResponse(
            query=final_state["query"],
            category=final_state["category"] or "unknown",
            response=final_state["response"] or {},
            latency_ms=final_state["latency_ms"]
        )
        
    except Exception as e:
        logger.error(f"Error processing support request: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
