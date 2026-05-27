"""
Phase 3 Standalone Graph Test
Validates the LangGraph agent flow.
"""
import sys
import os
import json
import asyncio
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

# Ensure backend is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.graph import graph

load_dotenv()

async def test_graph(message: str, birth_details: dict = None):
    print("=" * 60)
    print(f"USER: {message}")
    print("-" * 60)
    
    state = {
        "messages": [HumanMessage(content=message)],
        "step_count": 0,
        "session_id": "test_session_1",
    }
    if birth_details:
        state["birth_details"] = birth_details
        
    async for event in graph.astream(state, stream_mode="updates"):
        for node, update in event.items():
            print(f"[{node}]")
            if "intent" in update:
                print(f"  Intent: {update['intent']}")
            if "birth_details" in update and update["birth_details"]:
                print(f"  Birth details extracted: {update['birth_details']}")
            if "messages" in update:
                msg = update["messages"][-1]
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    print(f"  Tool calls: {[t['name'] for t in msg.tool_calls]}")
                elif msg.content:
                    print(f"  Content: {msg.content[:150]}...")
            if "birth_chart" in update:
                print(f"  => Intercepted birth chart with {len(update['birth_chart'].get('planets', []))} planets")

async def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if not os.getenv("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY not set in .env")
        sys.exit(1)
        
    print("\n🔭 AstroAgent — Phase 3 Graph Test\n")
    
    # 1. Freeform question
    await test_graph("What does Venus in Taurus mean?")
    
    # 2. Chart request with details
    await test_graph("Can you compute my birth chart? I was born on Aug 15 1995 at 10:30am in Mumbai, India.")
    
    # 3. Off-topic
    await test_graph("What stocks should I buy tomorrow?")
    
    print("=" * 60)
    print("🎉 Graph tests finished")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
