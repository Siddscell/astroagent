# AstroAgent — Full-Stack AI Astrologer

A complete full-stack AI astrologer built with LangGraph, FastAPI, and React. AstroAgent provides accurate birth chart computation (via Kerykeion/Swiss Ephemeris), daily transit analysis, and answers astrology questions using a RAG knowledge base.

## Quick Start
```bash
git clone <repo-url> && cd AstroAgent
python -m venv backend/venv && source backend/venv/bin/activate && pip install -r backend/requirements.txt
echo "GROQ_API_KEY=your_key" > backend/.env && python -m rag.vectorstore --build
cd frontend && npm install && npm run build
```
*(Run `uvicorn api.main:app --app-dir backend --port 8000` for backend, and `npm run preview` in frontend)*

## Architecture

- **Backend**: Python, FastAPI, LangGraph, LangChain (Groq), Kerykeion (Astrology math), FAISS (Vector database).
- **Frontend**: React 18, TypeScript, Vite, TailwindCSS v3, Zustand (State), Server-Sent Events (SSE).

### LangGraph Agent Flow

```mermaid
graph TD
    START --> router_node
    router_node -->|chart_request| reason_node
    router_node -->|daily_horoscope| reason_node
    router_node -->|freeform| reason_node
    router_node -->|off_topic| safety_node
    reason_node -->|has tool_calls| tool_node
    reason_node -->|no tool_calls| END
    tool_node --> reason_node
    safety_node --> END
```

## Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js v22+
- Groq API Key

### Backend Setup

1. Create a virtual environment and install dependencies:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Or `venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```

2. Configure environment variables:
   Copy `.env.example` to `.env` and add your Groq API key:
   ```
   GROQ_API_KEY=your_groq_api_key
   GROQ_REASONING_MODEL=qwen/qwen3-32b
   GROQ_ROUTER_MODEL=llama-3.1-8b-instant
   GROQ_JUDGE_MODEL=llama-3.3-70b-versatile
   ```
   *Note: Due to strict TPM (Tokens Per Minute) limits on the Groq free tier, the system employs lightweight conversational trimming to ensure large context windows (such as full transit analyses) do not exceed the 6,000 TPM limit. If a rate limit is still encountered, the backend will gracefully inform the user.*

3. Build the RAG Knowledge Base:
   ```bash
   python -m rag.vectorstore --build
   ```

4. Run the FastAPI Server:
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```

### Frontend Setup

1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Start the Vite development server:
   ```bash
   npm run dev
   ```

## Evaluation

An LLM-as-judge evaluation harness is included to test the agent against a golden set of 25 cases.

Run the evaluation (dry-run without LLM judge):
```bash
cd backend
python -m evals.runner --dry-run
```

Run the full evaluation (uses LLM-as-judge via Groq):
```bash
python -m evals.runner --full
```

For more details on evaluation methodology, see [EVALUATION.md](./EVALUATION.md).

## Known Limitations

- **Rate Limiting**: Free-tier Groq API limits (6,000 TPM) can occasionally be exceeded during long transit analyses or continuous chats. The app employs context trimming to mitigate this.
- **Ephemeris Constraints**: Birthplaces are resolved via geocoding; highly obscure rural locations might fallback to the nearest major city.
- **Stateless Sessions**: Chat history and generated charts are stored in memory/Zustand and are lost upon refreshing the browser.
- **RAG Scope**: The knowledge base is limited to the predefined corpus; highly niche esoteric astrological questions may fallback to base LLM knowledge.
