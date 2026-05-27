"""E2E test: SSE chat endpoint."""
import httpx
import json

data = {"session_id": "test-e2e-2", "message": "What does the Sun in Leo mean?"}
statuses = []
tokens = []
done_evt = None

with httpx.stream("POST", "http://127.0.0.1:8000/api/chat", json=data, timeout=120) as r:
    print(f"Status: {r.status_code}")
    buf = ""
    for chunk in r.iter_text():
        buf += chunk
        # SSE blocks are separated by double newline
        while "\n\n" in buf:
            block, buf = buf.split("\n\n", 1)
            event_type = None
            event_data = None
            for line in block.strip().split("\n"):
                if line.startswith("event: "):
                    event_type = line[7:].strip()
                elif line.startswith("data: "):
                    event_data = line[6:]

            if event_type and event_data:
                try:
                    parsed = json.loads(event_data)
                except Exception:
                    parsed = event_data

                if event_type == "status":
                    statuses.append(parsed)
                    print(f"  STATUS: {parsed}")
                elif event_type == "message":
                    tokens.append(parsed)
                elif event_type == "done":
                    done_evt = parsed
                    print(f"  DONE: {parsed}")
                elif event_type == "error":
                    print(f"  ERROR: {parsed}")

print(f"\n--- Results ---")
print(f"Status events (tool calls): {len(statuses)}")
print(f"Token events: {len(tokens)}")
print(f"Done event received: {done_evt is not None}")
if tokens:
    full_text = "".join(t.get("text", "") if isinstance(t, dict) else str(t) for t in tokens)
    print(f"Response length: {len(full_text)} chars")
    print(f"Response preview: {full_text[:300]}...")
else:
    print("WARNING: No token events received.")
