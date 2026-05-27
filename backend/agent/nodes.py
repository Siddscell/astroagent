"""
AstroAgent Nodes — LangGraph node functions for the agent graph.

Nodes:
    - router_node:  Classifies intent + extracts birth details
    - reason_node:  Main reasoning with tool calling
    - safety_node:  Warm refusal for off-topic/adversarial inputs
"""

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from agent.llm import get_llm

from agent.state import AgentState, BirthDetails
from agent.prompts import SYSTEM_PROMPT, ROUTER_PROMPT, SAFETY_RESPONSE, MAX_STEPS_RESPONSE
from agent.tools import geocode_place, compute_birth_chart, get_daily_transits, knowledge_lookup

logger = logging.getLogger(__name__)

# All available tools for the reason node
ALL_TOOLS = [geocode_place, compute_birth_chart, get_daily_transits, knowledge_lookup]


def _get_router_llm():
    """Fast, cheap LLM for intent classification."""
    return get_llm(role="router", temperature=0.0)


def _get_reason_llm():
    """Main reasoning LLM with tool calling."""
    return get_llm(role="reasoning", temperature=0.7)


# ─────────────────────────────────────────────────────────────
# Router Node
# ─────────────────────────────────────────────────────────────

async def router_node(state: AgentState, config: RunnableConfig) -> dict[str, Any]:
    """
    Classify user intent and extract birth details from the latest message.

    Reads the last user message, sends it through a fast LLM call with the
    router prompt, and returns the classified intent + any found birth details.
    """
    messages = state["messages"]
    if not messages:
        return {"intent": "freeform"}

    # Get the last user message
    last_msg = messages[-1]
    user_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    # Build context about existing birth details
    existing_bd = state.get("birth_details")
    context = ""
    if existing_bd:
        context = f"\nUser's known birth details: date={existing_bd.get('date')}, time={existing_bd.get('time')}, place={existing_bd.get('place')}"

    has_chart = state.get("birth_chart") is not None
    if has_chart:
        context += "\nUser's birth chart has already been computed."

    llm = _get_router_llm().bind(response_format={"type": "json_object"})
    router_messages = [
        SystemMessage(content=ROUTER_PROMPT),
        HumanMessage(content=f"User message: {user_text}{context}"),
    ]

    try:
        response = await llm.ainvoke(router_messages, config)
        raw = response.content
        if isinstance(raw, list):
            raw = "".join(block["text"] for block in raw if isinstance(block, dict) and block.get("type") == "text")
        raw = raw.strip()

        # Parse JSON response — handle potential markdown wrapping
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        parsed = json.loads(raw)
        intent = parsed.get("intent", "freeform")
        birth_found = parsed.get("birth_details_found", {})

        logger.info(f"Router: intent={intent}, reasoning={parsed.get('reasoning', '')}")

        # Build updates
        updates: dict[str, Any] = {"intent": intent}

        # Merge any newly found birth details with existing ones
        if birth_found and any(v is not None for v in birth_found.values()):
            current_bd = dict(existing_bd) if existing_bd else {
                "date": None, "time": None, "place": None,
                "lat": None, "lon": None, "timezone": None,
            }
            if birth_found.get("date"):
                current_bd["date"] = birth_found["date"]
            if birth_found.get("time"):
                current_bd["time"] = birth_found["time"]
            if birth_found.get("place"):
                current_bd["place"] = birth_found["place"]
            updates["birth_details"] = current_bd

        return updates

    except (json.JSONDecodeError, Exception) as e:
        logger.warning(f"Router parsing failed: {e}, defaulting to freeform")
        return {"intent": "freeform"}


# ─────────────────────────────────────────────────────────────
# Reason Node
# ─────────────────────────────────────────────────────────────

async def reason_node(state: AgentState, config: RunnableConfig) -> dict[str, Any]:
    """
    Main reasoning node — generates a response or requests tool calls.

    Has access to the full conversation history, birth details, computed chart,
    and all four tools. Returns either tool calls (which route to tool_node)
    or a final text response.
    """
    # Check step count guard
    step_count = state.get("step_count", 0)
    if step_count > 6:
        logger.warning("Step count exceeded 6, forcing end with partial answer")
        return {
            "messages": [AIMessage(content=MAX_STEPS_RESPONSE)],
            "step_count": step_count + 1,
        }

    # Build system message with current context
    system_parts = [SYSTEM_PROMPT]

    birth_details = state.get("birth_details")
    if birth_details:
        bd_info = f"\n\nUser's birth details: {json.dumps(birth_details, default=str)}"
        system_parts.append(bd_info)

    birth_chart = state.get("birth_chart")
    if birth_chart:
        # Include a summary, not the full chart (too verbose for context)
        planets = birth_chart.get("planets", {})
        chart_summary = "User's natal chart (already computed):\n"
        for planet, data in planets.items():
            chart_summary += f"  {planet.capitalize()}: {data['sign']} {data['position']}°"
            if data.get("retrograde"):
                chart_summary += " (R)"
            chart_summary += "\n"
        asc = birth_chart.get("ascendant", {})
        if asc and not birth_chart.get("time_unknown"):
            chart_summary += f"  Ascendant: {asc['sign']} {asc['position']}°\n"
        if birth_chart.get("time_unknown"):
            chart_summary += "  Note: Birth time unknown — Ascendant and house placements are approximate.\n"
        system_parts.append(f"\n\n{chart_summary}")

    system_content = "\n".join(system_parts)

    # Context Trimming (Keep roughly the last 6 conversational turns to prevent 413 TPM limits)
    # We always keep the SystemMessage and the most recent tool interactions + user messages
    trimmed_messages = state["messages"]
    MAX_MESSAGES = 10
    if len(trimmed_messages) > MAX_MESSAGES:
        logger.info(f"Trimming context from {len(trimmed_messages)} to {MAX_MESSAGES} messages to save tokens.")
        # Ensure we always keep the very last few messages intact
        trimmed_messages = trimmed_messages[-MAX_MESSAGES:]
        
        # If the first trimmed message is a ToolMessage, we might orphan it from its AIMessage
        # For safety, let's just make sure we drop everything before the slice.
        # Note: LangChain requires ToolMessages to be preceded by AIMessages that called them, 
        # but since we are trimming strictly from the start, we might break that chain.
        # To be safe, we find the index of the first HumanMessage in our slice and start there.
        first_human_idx = 0
        for i, msg in enumerate(trimmed_messages):
            if isinstance(msg, HumanMessage):
                first_human_idx = i
                break
        trimmed_messages = trimmed_messages[first_human_idx:]

    # Build message list for LLM
    llm_messages = [SystemMessage(content=system_content)]
    llm_messages.extend(trimmed_messages)

    # Bind tools and invoke (async so streaming events are emitted)
    llm = _get_reason_llm()
    llm_with_tools = llm.bind_tools(ALL_TOOLS, parallel_tool_calls=False)
    
    try:
        response = await llm_with_tools.ainvoke(llm_messages, config)
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Reasoning LLM failed: {error_msg}")
        
        fallback_content = "I'm having trouble processing that right now due to a temporary service interruption. Please try again in a moment."
        if "429" in error_msg or "rate limit" in error_msg.lower():
            fallback_content = "I've hit a temporary rate limit. Please wait a few seconds and try your request again! ⏱️"
        elif "413" in error_msg or "too large" in error_msg.lower():
            fallback_content = "The conversation history is too long for my current memory limits. Please start a new session or ask a shorter question! 🧠"
            
        return {
            "messages": [AIMessage(content=fallback_content)],
            "step_count": step_count + 1,
        }

    return {
        "messages": [response],
        "step_count": step_count + 1,
    }


# ─────────────────────────────────────────────────────────────
# Safety Node
# ─────────────────────────────────────────────────────────────

def safety_node(state: AgentState) -> dict[str, Any]:
    """
    Return a warm refusal for off-topic or adversarial inputs.

    Does NOT call any tools — just returns a static safety response.
    """
    return {
        "messages": [AIMessage(content=SAFETY_RESPONSE)],
    }
