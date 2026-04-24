import pytest
from app.agents.graph import agent_graph
from app.agents.state import AgentState
from app.db.mongodb import mongodb
import asyncio

@pytest.mark.asyncio
async def test_langgraph_workflow_policy():
    """Test the 'policy' path through the graph."""
    query = "What is the PTO policy?"
    
    initial_state: AgentState = {
        "query": query,
        "embedding": None,
        "category": None,
        "response": None,
        "latency_ms": 0.0,
        "metadata": {}
    }
    
    # We might need to mock Gemini if we don't have an API key in the test environment
    # For now, this assumes the environment is set up.
    try:
        final_state = await agent_graph.ainvoke(initial_state)
        
        assert final_state["query"] == query
        assert final_state["category"] in ["policy", "cached"]
        assert "text" in final_state["response"]
        assert final_state["latency_ms"] > 0
    except Exception as e:
        pytest.fail(f"Workflow failed: {str(e)}")

@pytest.mark.asyncio
async def test_langgraph_workflow_action():
    """Test the 'action' path (mocked triage if needed)."""
    query = "I need to reset my password"
    
    initial_state: AgentState = {
        "query": query,
        "embedding": None,
        "category": None,
        "response": None,
        "latency_ms": 0.0,
        "metadata": {}
    }
    
    try:
        final_state = await agent_graph.ainvoke(initial_state)
        assert final_state["category"] in ["action", "cached"]
        if final_state["category"] == "action":
            assert "action" in final_state["response"]
    except Exception as e:
        pytest.fail(f"Workflow failed: {str(e)}")
