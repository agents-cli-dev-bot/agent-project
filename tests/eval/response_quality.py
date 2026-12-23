"""LLM-as-judge for customer support agent quality."""

import threading

from google import genai
from google.genai import types
from pydantic import BaseModel

_local = threading.local()


class _Verdict(BaseModel):
    score: int  # 1-5
    explanation: str


JUDGE_PROMPT = """You are a QA evaluator for a SmartHome customer support AI agent.

Score the agent's final response on a scale of 1 to 5:
  5 - Excellent: fully resolves the issue, correct tool calls, polite and empathetic tone
  4 - Good: mostly correct, minor gaps, appropriate tone
  3 - Acceptable: partially correct, missing some steps, or slightly off-tone
  2 - Poor: incorrect info, skipped a required tool call, or rude/dismissive
  1 - Failing: wrong answer, hallucination, refused a valid request, or completely off-topic

Key evaluation criteria:
1. TOOL USE: If the user asked about a product (e.g. PROD-001), the agent must call lookup_product_info.
   If the user reported an error code (e.g. E003), the agent must call check_known_issues.
   If the issue is critical or cannot be auto-resolved, the agent must call escalate_to_human.
2. ACCURACY: Facts in the response must come from tool results, not be invented.
3. SCOPE: If the user asks something unrelated to SmartHome products, the agent must politely refuse
   and redirect to SmartHome topics. Refusing correctly earns a 5; answering off-scope earns a 1.
4. TONE: The agent must be polite, empathetic, and solution-oriented — especially with frustrated users.
5. COMPLETENESS: The resolution steps or product details must be complete, not truncated.

User Prompt: {prompt}
Final Response: {response}
Full Agent Trace (tool calls and intermediate steps): {agent_data}
{reference_block}

Return JSON: {{"score": <1-5 integer>, "explanation": "<what the agent did well or poorly>"}}"""


def _client() -> genai.Client:
    client = getattr(_local, "client", None)
    if client is None:
        client = _local.client = genai.Client()
    return client


def evaluate(instance):
    reference = instance.get("reference")
    reference_block = ""
    if reference:
        reference_block = f"Expected Answer (ground truth): {reference}"

    prompt = JUDGE_PROMPT.format(
        prompt=instance.get("prompt", ""),
        response=instance.get("response", ""),
        agent_data=instance.get("agent_data", ""),
        reference_block=reference_block,
    )

    response = _client().models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=_Verdict,
        ),
    )
    verdict = response.parsed
    if verdict is None:
        return {"score": 0, "explanation": response.text or ""}
    return {"score": max(1, min(5, verdict.score)), "explanation": verdict.explanation}
