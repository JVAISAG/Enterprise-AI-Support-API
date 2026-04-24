import time
import logging
from typing import Dict, Any
from app.agents.state import AgentState
from app.db.semantic_cache import semantic_cache
from app.db.mongodb import mongodb
from app.services.embedding import embedding_service
from app.core.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

async def check_cache_node(state: AgentState) -> AgentState:
    """Check semantic cache for >95% similarity."""
    start_time = time.time()
    
    # 1. Embed the query
    embedding = embedding_service.get_embeddings(state["query"])
    state["embedding"] = embedding
    
    # 2. Check cache
    cached_response = await semantic_cache.get(embedding)
    
    if cached_response:
        state["category"] = "cached"
        state["response"] = cached_response
        logger.info(f"Cache hit for query: {state['query']}")
    else:
        state["category"] = None
        logger.info(f"Cache miss for query: {state['query']}")
        
    state["latency_ms"] = (time.time() - start_time) * 1000
    return state

async def triage_node(state: AgentState) -> AgentState:
    """Gemini-powered router to classify intent."""
    start_time = time.time()
    
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", google_api_key=settings.GOOGLE_API_KEY)
    
    system_prompt = (
        "You are an AI support triage agent. Classify the user query into one of three categories:\n"
        "1. 'policy': Questions about company rules, procedures, or general information that can be answered from a knowledge base.\n"
        "2. 'action': Standard IT requests like password resets, account unlocks, or specific technical tasks.\n"
        "3. 'escalate': Queries that are urgent, complex, abusive, or unreadable.\n\n"
        "Respond ONLY with one of the words: 'policy', 'action', or 'escalate'."
    )
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["query"])
    ]
    
    response = await llm.ainvoke(messages)
    category = response.content.strip().lower()
    
    # Simple validation/fallback
    if category not in ["policy", "action", "escalate"]:
        category = "escalate"
        
    state["category"] = category
    state["latency_ms"] += (time.time() - start_time) * 1000
    return state

from app.db.vector_store import vector_store

async def policy_rag_node(state: AgentState) -> AgentState:
    """Path A: Retrieve from Vector DB and generate answer using context."""
    start_time = time.time()
    
    # 1. Retrieve context from ChromaDB
    context_docs = await vector_store.query(state["query"])
    context_text = "\n\n".join([doc["content"] for doc in context_docs])
    
    # 2. Generate grounded response with Gemini
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", google_api_key=settings.GOOGLE_API_KEY)
    
    system_prompt = (
        "You are a helpful AI Support Agent. Answer the user query using ONLY the provided context.\n"
        "If the answer is not in the context, politely state that you don't have that information.\n\n"
        f"CONTEXT:\n{context_text}"
    )
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["query"])
    ]
    
    response = await llm.ainvoke(messages)
    
    state["response"] = {
        "text": response.content,
        "sources": [doc["metadata"] for doc in context_docs],
        "route": "policy"
    }
    
    # Update semantic cache for cost optimization
    await semantic_cache.set(state["embedding"], state["response"])
    
    state["latency_ms"] += (time.time() - start_time) * 1000
    return state

async def action_node(state: AgentState) -> AgentState:
    """Path B: Return mocked JSON action payload."""
    start_time = time.time()
    state["response"] = {
        "action": "it_action_triggered", 
        "details": "Mocked JSON payload for IT automation.",
        "route": "action"
    }
    state["latency_ms"] += (time.time() - start_time) * 1000
    return state

async def escalate_node(state: AgentState) -> AgentState:
    """Path C: Flag for human intervention."""
    start_time = time.time()
    state["response"] = {
        "status": "escalated", 
        "message": "This request requires human intervention and has been flagged.",
        "route": "escalate"
    }
    state["latency_ms"] += (time.time() - start_time) * 1000
    return state

async def log_results_node(state: AgentState) -> AgentState:
    """Final node to log to MongoDB asynchronously."""
    interaction_log = {
        "timestamp": time.time(),
        "query": state["query"],
        "route": state["category"],
        "latency_ms": state["latency_ms"],
        "response": state["response"],
        "metadata": state.get("metadata", {})
    }
    # Asynchronous logging to MongoDB
    await mongodb.log_interaction(interaction_log)
    return state
