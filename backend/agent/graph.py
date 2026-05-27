"""
AstroAgent Graph — LangGraph StateGraph definition.

Connects the router, reasoning, tool, and safety nodes into a cyclical graph.
Includes a custom ToolNode wrapper to intercept chart computations and cache
the result in the state.
"""

import json
import logging
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import ToolMessage

from agent.state import AgentState
from agent.nodes import router_node, reason_node, safety_node, ALL_TOOLS

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# Custom Tool Interceptor
# ─────────────────────────────────────────────────────────────

class AstroToolNode(ToolNode):
    """
    Custom ToolNode that intercepts the output of compute_birth_chart
    and caches it in the graph state for future reasoning steps.
    """
    
    def invoke(self, input_state: AgentState, config: dict = None, **kwargs):
        # Run the standard ToolNode
        result = super().invoke(input_state, config, **kwargs)
        
        # Look for compute_birth_chart tool messages to extract the chart
        tool_messages = result.get("messages", [])
        for msg in tool_messages:
            if isinstance(msg, ToolMessage) and msg.name == "compute_birth_chart":
                try:
                    # Tool output is a string (JSON stringified by LangChain)
                    chart_data = json.loads(msg.content)
                    if "error" not in chart_data:
                        logger.info("Intercepted valid birth chart, caching in state.")
                        # Return standard result PLUS the birth_chart to update state
                        result["birth_chart"] = chart_data
                except json.JSONDecodeError:
                    pass
                    
        # Update tool_outputs for the trace (useful for debugging/UI)
        outputs = []
        for msg in tool_messages:
            if isinstance(msg, ToolMessage):
                try:
                    parsed = json.loads(msg.content)
                except:
                    parsed = msg.content
                outputs.append({"tool": msg.name, "output": parsed})
                
        if outputs:
            result["tool_outputs"] = outputs
            
        return result


# ─────────────────────────────────────────────────────────────
# Conditional Edges
# ─────────────────────────────────────────────────────────────

def route_after_router(state: AgentState) -> Literal["reason_node", "safety_node"]:
    """Route based on intent classification."""
    intent = state.get("intent", "freeform")
    if intent == "off_topic":
        return "safety_node"
    return "reason_node"


def route_after_reason(state: AgentState) -> Literal["tool_node", "__end__"]:
    """Route to tools if tool calls exist, else end."""
    messages = state.get("messages", [])
    if not messages:
        return "__end__"
        
    last_message = messages[-1]
    # Check if the LLM generated tool calls
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_node"
        
    return "__end__"


# ─────────────────────────────────────────────────────────────
# Build Graph
# ─────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Compile and return the AstroAgent LangGraph."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("router_node", router_node)
    workflow.add_node("reason_node", reason_node)
    workflow.add_node("tool_node", AstroToolNode(ALL_TOOLS))
    workflow.add_node("safety_node", safety_node)

    # Define edges
    workflow.add_edge(START, "router_node")
    
    # Router -> Reason or Safety
    workflow.add_conditional_edges(
        "router_node",
        route_after_router,
        {
            "reason_node": "reason_node",
            "safety_node": "safety_node",
        }
    )

    # Reason -> Tools or END
    workflow.add_conditional_edges(
        "reason_node",
        route_after_reason,
        {
            "tool_node": "tool_node",
            "__end__": END,
        }
    )

    # Tools always loop back to Reason
    workflow.add_edge("tool_node", "reason_node")
    
    # Safety goes to END
    workflow.add_edge("safety_node", END)

    return workflow.compile()

# Global compiled graph for imports
graph = build_graph()
