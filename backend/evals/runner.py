"""
AstroAgent Evaluation Runner.

Reads golden_set.jsonl, runs the LangGraph agent on each input, and uses
an LLM-as-judge to evaluate the output against expected traits.

Usage:
  python -m evals.runner             # Default: dry-run (skips LLM judge)
  python -m evals.runner --dry-run   # Runs agent, skips LLM judge
  python -m evals.runner --full      # Runs agent + LLM judge
"""
import sys
import os
import json
import argparse
import logging
import asyncio
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, ToolMessage

# Ensure backend is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.graph import graph
from evals.judges import evaluate_response
from evals.scorecard import print_scorecard

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

GOLDEN_SET_PATH = Path(__file__).parent / "golden_set.jsonl"

def load_test_cases():
    cases = []
    if not GOLDEN_SET_PATH.exists():
        print(f"Error: Could not find {GOLDEN_SET_PATH}")
        sys.exit(1)
        
    with open(GOLDEN_SET_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


async def run_agent(input_text: str) -> dict:
    """Runs the graph and returns execution metrics and final response."""
    state = {
        "messages": [HumanMessage(content=input_text)],
        "step_count": 0,
        "session_id": "eval_session"
    }
    
    final_text = ""
    tool_call_count = 0
    error_msg = ""
    
    start = time.perf_counter()
    try:
        async for event in graph.astream(state):
            for node, update in event.items():
                if "messages" in update:
                    for msg in update["messages"]:
                        if isinstance(msg, ToolMessage) or msg.__class__.__name__ == "ToolMessage":
                            tool_call_count += 1
                    
                    msg = update["messages"][-1]
                    if hasattr(msg, "content") and msg.content and isinstance(msg.content, str):
                        final_text = msg.content
    except Exception as e:
        logger.error(f"Agent failed on input '{input_text}': {e}")
        error_msg = str(e)
        final_text = f"ERROR: {str(e)}"
        
    end = time.perf_counter()
    latency_ms = round((end - start) * 1000)
    
    return {
        "final_text": final_text,
        "tool_call_count": tool_call_count,
        "latency_ms": latency_ms,
        "error": error_msg
    }


async def run_evals(is_full: bool):
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY is not set.")
        sys.exit(1)
        
    cases = load_test_cases()
    print(f"Loaded {len(cases)} test cases from golden_set.jsonl")
    
    mode = "FULL (with LLM Judge)" if is_full else "DRY-RUN (Agent only, deterministic checks)"
    print(f"Starting Evaluation Runner in {mode} mode...\n")
    
    results = []
    
    for idx, case in enumerate(cases, 1):
        print(f"Running [{idx}/{len(cases)}] {case['case_id']}...", end="", flush=True)
        
        # 1. Get Agent Response Metrics
        agent_result = await run_agent(case["input"])
        agent_response = agent_result["final_text"]
        
        # 2. Evaluate
        if not is_full:
            # Deterministic check (did it return something?)
            passed = bool(agent_response) and not agent_response.startswith("ERROR")
        else:
            # LLM as Judge
            passed, _ = evaluate_response(
                user_input=case["input"],
                agent_response=agent_response,
                expected_traits=case["expected_traits"]
            )
            
        status_str = "PASS" if passed else "FAIL"
        print(f" {'✅' if passed else '❌'}")
        
        results.append({
            "id": case["case_id"],
            "category": case["category"],
            "status": status_str,
            "latency_ms": agent_result["latency_ms"],
            "tool_call_count": agent_result["tool_call_count"],
            "response_length": len(agent_response),
            "error": agent_result["error"]
        })
        
    print_scorecard(results, mode="full" if is_full else "dry-run")


if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description="AstroAgent Evaluation Runner")
    parser.add_argument("--full", action="store_true", help="Run full evaluation with LLM judge")
    parser.add_argument("--dry-run", action="store_true", help="Skip LLM judge (default)")
    
    args = parser.parse_args()
    
    # Default is dry-run unless --full is explicitly passed
    is_full = args.full
    
    asyncio.run(run_evals(is_full=is_full))
