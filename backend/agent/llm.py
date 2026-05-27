import os
from langchain_groq import ChatGroq

def get_llm(role="reasoning", temperature=0, **kwargs):
    """
    Centralized LLM provider module.
    Returns a ChatGroq instance based on the requested role.
    """
    if role == "router":
        model_name = os.getenv("GROQ_ROUTER_MODEL", "llama-3.1-8b-instant")
    elif role == "judge":
        model_name = os.getenv("GROQ_JUDGE_MODEL", "llama-3.3-70b-versatile")
    else:
        model_name = os.getenv("GROQ_REASONING_MODEL", "qwen/qwen3-32b")
        
    return ChatGroq(
        model=model_name,
        temperature=temperature,
        streaming=True,
        **kwargs
    )
