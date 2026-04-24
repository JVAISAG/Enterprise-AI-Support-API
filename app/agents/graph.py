from typing import Literal
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes import (
    check_cache_node,
    triage_node,
    policy_rag_node,
    action_node,
    escalate_node,
    log_results_node
)

# Workflow Routing Logic
def route_after_cache(state: AgentState) -> Literal["triage", "logging"]:
    if state["category"] == "cached":
        return "logging"
    return "triage"

def route_after_triage(state: AgentState) -> Literal["policy", "action", "escalate"]:
    return state["category"]

# Define the Graph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("check_cache", check_cache_node)
workflow.add_node("triage", triage_node)
workflow.add_node("policy_rag", policy_rag_node)
workflow.add_node("action_handler", action_node)
workflow.add_node("escalate_handler", escalate_node)
workflow.add_node("logging", log_results_node)

# Define Edges
workflow.set_entry_point("check_cache")

workflow.add_conditional_edges(
    "check_cache",
    route_after_cache,
    {
        "triage": "triage",
        "logging": "logging"
    }
)

workflow.add_conditional_edges(
    "triage",
    route_after_triage,
    {
        "policy": "policy_rag",
        "action": "action_handler",
        "escalate": "escalate_handler"
    }
)

# All paths eventually lead to logging
workflow.add_edge("policy_rag", "logging")
workflow.add_edge("action_handler", "logging")
workflow.add_edge("escalate_handler", "logging")
workflow.add_edge("logging", END)

# Compile the graph
agent_graph = workflow.compile()
