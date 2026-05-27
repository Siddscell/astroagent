"""
AgentState — Shared state schema for the AstroAgent LangGraph graph.

All nodes read from and write to this state. The `messages` and `tool_outputs`
fields use `operator.add` annotation so appending is automatic across graph steps.
"""

from typing import TypedDict, Annotated, Optional
from langchain_core.messages import BaseMessage
import operator


class BirthDetails(TypedDict):
    """User's birth information for chart computation."""
    date: str                   # YYYY-MM-DD
    time: Optional[str]         # HH:MM (24h) — None if unknown
    place: str                  # Free-text location string
    lat: Optional[float]        # Latitude (decimal degrees)
    lon: Optional[float]        # Longitude (decimal degrees)
    timezone: Optional[str]     # IANA timezone e.g. "Asia/Kolkata"


class AgentState(TypedDict):
    """
    Full graph state passed between all LangGraph nodes.

    Attributes:
        messages:       Chat history (LangChain BaseMessage list, append-only).
        birth_details:  Parsed birth info from user, populated by router_node.
        birth_chart:    Computed chart dict, cached after first computation.
        intent:         Classified intent from router_node.
        tool_outputs:   Accumulated tool results for the current turn.
        step_count:     Loop-guard counter — graph terminates if > 6.
        session_id:     Unique session identifier for persistence.
    """
    messages: Annotated[list[BaseMessage], operator.add]
    birth_details: Optional[BirthDetails]
    birth_chart: Optional[dict]
    intent: Optional[str]       # "chart_request" | "daily_horoscope" | "freeform" | "off_topic"
    tool_outputs: Annotated[list[dict], operator.add]
    step_count: int
    session_id: str
