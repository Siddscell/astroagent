"""
Test script for the FastAPI backend.
"""
import sys
import os
import json
import asyncio
from httpx import AsyncClient, ASGITransport
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api.main import app

def test_health():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    print("✓ Health check passed:", resp.json())

async def test_chat():
    print("\nStarting SSE Chat Test...")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # POST to /chat (SSE endpoint)
        payload = {
            "session_id": "api_test_session",
            "message": "Hi, I'm just saying hello!"
        }
        
        async with client.stream("POST", "/api/chat", json=payload) as response:
            assert response.status_code == 200
            
            print("Receiving stream:")
            async for line in response.aiter_lines():
                if not line:
                    continue
                if line.startswith("event:"):
                    event_type = line[6:].strip()
                elif line.startswith("data:"):
                    data_str = line[5:].strip()
                    try:
                        data = json.loads(data_str)
                        if event_type == "status":
                            print(f"  [STATUS] {data['status']}")
                        elif event_type == "message":
                            print(data['text'], end="", flush=True)
                        elif event_type == "done":
                            print(f"\n  [DONE] Chart exists: {data['has_chart']}")
                        elif event_type == "error":
                            print(f"\n  [ERROR] {data['error']}")
                    except json.JSONDecodeError:
                        print(f"Raw data: {data_str}")

if __name__ == "__main__":
    test_health()
    asyncio.run(test_chat())
    print("\n✓ API tests complete!")
