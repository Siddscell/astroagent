"""
AstroAgent API — FastAPI Application
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import router

load_dotenv()

app = FastAPI(
    title="AstroAgent API",
    description="Backend for the AI Astrologer",
    version="1.0.0",
)

# Enable CORS for the React frontend (running on port 5173 typically)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "AstroAgent API"}

if __name__ == "__main__":
    import uvicorn
    # Allow running directly via python main.py
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
