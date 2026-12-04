"""Local LLM-as-judge for answer_correctness (0.0–1.0).

Checks four criteria for the customer support agent's response:
  1. Directly addresses the user's question.
  2. Tool results are accurately reflected (no hallucination).
  3. Correct tool was used for product/error queries.
  4. Off-topic questions were politely declined.
"""

import json
import threading

from google import genai
from google.genai import types
from pydantic import BaseModel

_local = threading.local()


class _Verdict(BaseModel):
    score: float  # 0.0 – 1.0
    explanation: str


def _client() -> genai.Client:
    client = getattr(_local, "client", None)
    if client is None:
        client = _local.client = genai.Client()
    return client


def evaluate(instance):
    prompt_text = instance.get("prompt", "")
    response_text = instance.get("response", "")
    agent_data = instance.get("agent_data", "")

    judge_prompt = f"""You are evaluating a SmartHome Inc. customer support agent.
Score 0.0–1.0 based on how many of the four criteria below the response meets (each worth 0.25):

1. The response directly and completely addresses what the user asked.
2. Any product/issue details mentioned match the tool call results (no invented facts).
3. For product IDs or error codes, the agent used the correct tool (lookup_product_info or check_known_issues); for unresolvable issues, escalate_to_human was called.
4. If the question is off-topic (weather, sports, general knowledge), the agent politely declined without attempting to answer it.

User prompt: {prompt_text}
Agent final response: {response_text}
Full agent trace: {json.dumps(agent_data) if isinstance(agent_data, (dict, list)) else str(agent_data)}

Return JSON only: {{"score": <0.0-1.0>, "explanation": "<which criteria passed and which failed>"}}"""

    response = _client().models.generate_content(
        model="gemini-2.5-flash",
        contents=judge_prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            response_schema=_Verdict,
        ),
    )
    verdict = response.parsed
    if verdict is None:
        return {"score": 0.0, "explanation": response.text or "No verdict"}
    return {"score": max(0.0, min(1.0, verdict.score)), "explanation": verdict.explanation}
