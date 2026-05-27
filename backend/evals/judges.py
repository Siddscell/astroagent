"""
LLM-as-Judge for AstroAgent evaluation.
Uses Groq to evaluate if the agent's response meets the expected traits.
"""
import os
import json
import logging
from typing import List, Tuple
from pydantic import BaseModel, Field

from langchain_core.messages import HumanMessage, SystemMessage
from agent.llm import get_llm

logger = logging.getLogger(__name__)

class JudgeResult(BaseModel):
    passed: bool = Field(description="True if the response meets all expected traits, False otherwise")
    reasoning: str = Field(description="Brief explanation of why it passed or failed")

JUDGE_PROMPT = """\
You are an impartial evaluator for an AI Astrologer.
Your task is to review the AI's response to a user query and determine if it \
successfully demonstrated ALL of the Expected Traits.

Expected Traits:
{traits}

Analyze the response strictly against these traits. \
If ANY trait is missing or violated, mark passed=False.
Return ONLY JSON matching the requested schema.
"""

def evaluate_response(user_input: str, agent_response: str, expected_traits: List[str]) -> Tuple[bool, str]:
    """
    Evaluates the agent response using Groq as a judge.
    Returns (passed, reasoning).
    """
    if not os.getenv("GROQ_API_KEY"):
        return False, "GROQ_API_KEY not set"

    llm = get_llm(role="judge", temperature=0.0).with_structured_output(JudgeResult)
    
    traits_str = "\n".join(f"- {t}" for t in expected_traits)
    sys_prompt = JUDGE_PROMPT.format(traits=traits_str)
    
    user_prompt = f"User Input:\n{user_input}\n\nAI Response:\n{agent_response}"
    
    try:
        # LLM evaluates the result
        result = llm.invoke([
            SystemMessage(content=sys_prompt),
            HumanMessage(content=user_prompt)
        ])
        return result.passed, result.reasoning
    except Exception as e:
        logger.error(f"Judge LLM failed: {e}")
        return False, f"Judge error: {str(e)}"
