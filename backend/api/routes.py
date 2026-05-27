"""
AstroAgent API — Routes

Endpoints:
  - GET /api/session/{session_id}  -> Load session state
  - POST /api/chat                 -> Streaming SSE chat endpoint
"""
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from agent.graph import graph
from agent.state import AgentState

logger = logging.getLogger(__name__)

router = APIRouter()

# ─────────────────────────────────────────────────────────────
# Session Persistence (JSON file based for simplicity)
# ─────────────────────────────────────────────────────────────

SESSION_DIR = Path(__file__).parent.parent / "sessions"
SESSION_DIR.mkdir(exist_ok=True)


def _get_session_path(session_id: str) -> Path:
    return SESSION_DIR / f"{session_id}.json"


def _load_session(session_id: str) -> dict:
    path = _get_session_path(session_id)
    if not path.exists():
        return {"messages": [], "birth_details": None, "birth_chart": None}
    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    # Reconstruct LangChain message objects
    messages = []
    for m in data.get("messages", []):
        if m["type"] == "human":
            messages.append(HumanMessage(content=m["content"]))
        elif m["type"] == "ai":
            messages.append(AIMessage(content=m["content"]))
        elif m["type"] == "tool":
            messages.append(ToolMessage(content=m["content"], tool_call_id=m.get("tool_call_id", "0")))
            
    return {
        "messages": messages,
        "birth_details": data.get("birth_details"),
        "birth_chart": data.get("birth_chart"),
    }


def _save_session(session_id: str, state: dict):
    # Serialize messages
    serializable_msgs = []
    for m in state.get("messages", []):
        if isinstance(m, HumanMessage):
            serializable_msgs.append({"type": "human", "content": m.content})
        elif isinstance(m, AIMessage):
            serializable_msgs.append({"type": "ai", "content": str(m.content)})
        elif isinstance(m, ToolMessage):
            serializable_msgs.append({"type": "tool", "content": str(m.content), "tool_call_id": m.tool_call_id})
            
    data = {
        "messages": serializable_msgs,
        "birth_details": state.get("birth_details"),
        "birth_chart": state.get("birth_chart"),
    }
    
    with open(_get_session_path(session_id), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ─────────────────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: str
    message: str


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Fetch session state to restore frontend UI."""
    data = _load_session(session_id)
    # Return serializable format
    return {
        "session_id": session_id,
        "has_chart": bool(data.get("birth_chart")),
        "birth_details": data.get("birth_details"),
        "message_count": len(data.get("messages", []))
    }


@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Handle a chat message and stream the response back using SSE.
    Streams both node updates (for UI indicators) and token chunks.
    """
    session_id = request.session_id
    user_msg = request.message
    
    # Load past state
    state_data = _load_session(session_id)
    messages = state_data["messages"]
    messages.append(HumanMessage(content=user_msg))
    
    # Prepare initial state for the graph
    initial_state = {
        "messages": messages,
        "step_count": 0,
        "session_id": session_id,
        "birth_details": state_data.get("birth_details"),
        "birth_chart": state_data.get("birth_chart"),
    }

    async def event_generator():
        final_state = dict(initial_state)
        
        try:
            # We use astream_events to get both node execution steps and LLM tokens
            async for event in graph.astream_events(initial_state, version="v2"):
                kind = event["event"]
                name = event.get("name", "")
                
                # 1. Yield tool execution status
                if kind == "on_tool_start":
                    yield {
                        "event": "status",
                        "data": json.dumps({"status": f"Calling {name}..."})
                    }
                    
                # 2. Stream LLM tokens for the final response
                elif kind == "on_chat_model_stream" and name.startswith("Chat"):
                    if event.get("metadata", {}).get("langgraph_node") == "router_node":
                        continue
                        
                    chunk = event["data"]["chunk"]
                    if chunk.content:
                        content = chunk.content
                        if isinstance(content, list):
                            content = "".join(b.get("text", "") for b in content if isinstance(b, dict))
                            
                        yield {
                            "event": "message",
                            "data": json.dumps({"text": content})
                        }
                        
                # 3. Capture final state updates (like new charts or intent)
                elif kind == "on_chain_end" and name == "LangGraph":
                    # The main graph output
                    output = event["data"].get("output", {})
                    # Update our local final_state reference
                    if "birth_details" in output:
                        final_state["birth_details"] = output["birth_details"]
                    if "birth_chart" in output:
                        final_state["birth_chart"] = output["birth_chart"]
                    if "messages" in output:
                        final_state["messages"] = output["messages"]
                        
            # Save the updated state
            _save_session(session_id, final_state)
            
            # Send done event
            yield {
                "event": "done",
                "data": json.dumps({"status": "complete", "has_chart": bool(final_state.get("birth_chart"))})
            }
            
        except Exception as e:
            logger.error(f"Error during stream: {e}", exc_info=True)
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)})
            }
            
    return EventSourceResponse(event_generator())
