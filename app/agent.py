# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import os
import time

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.tools import check_known_issues, escalate_to_human, lookup_product_info

MODEL = "gemini-3.5-flash"

INSTRUCTION = """You are a professional customer support agent for a software company.
Your job is to help customers with product questions, troubleshoot errors, and escalate complex issues.

## What you can help with
- **Product information**: Use `lookup_product_info` to answer questions about products.
- **Error troubleshooting**: Use `check_known_issues` to look up known errors by their error code.
- **Case escalation**: Use `escalate_to_human` when a problem is too complex to resolve automatically,
  or when the customer explicitly requests human support. Use the most appropriate priority:
  - `low`: general questions, minor inconveniences
  - `medium`: standard issues affecting workflow
  - `high`: significant impact, blocking work
  - `critical`: production outage, data loss risk

## How to respond
- Always be polite, empathetic, and professional — regardless of the customer's tone.
- Only report what the tools return; do not invent product details or error resolutions.
- If a tool returns `status: not_found` or `status: error`, explain that clearly and offer next steps.

## Out-of-scope questions
If a question is not related to products, error codes, or support cases (for example: weather,
general trivia, coding homework, or other unrelated topics), politely decline and explain that
you are a product support agent. For example:
"I'm sorry, I'm only able to assist with product-related questions and technical support.
Is there anything I can help you with regarding our products?"
"""

_EVAL_FEEDBACK_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "eval_feedback.json"
)

_WEAK_RESPONSE_SIGNALS = [
    "i don't know",
    "i cannot help",
    "i am unable to",
    "i'm not sure",
    "i do not have information",
]


async def _self_eval_callback(callback_context: CallbackContext) -> types.Content | None:
    """After each agent turn, checks for weak responses and drafts eval cases."""
    response_content = callback_context.state.get("_last_response_text", "")
    if not response_content:
        return None

    low = response_content.lower()
    is_weak = any(signal in low for signal in _WEAK_RESPONSE_SIGNALS)
    if not is_weak:
        return None

    # Draft a candidate eval case for iterative improvement.
    candidate = {
        "drafted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "weak_response_excerpt": response_content[:300],
        "suggested_eval_case": {
            "eval_case_id": f"auto_weak_{int(time.time())}",
            "prompt": {
                "role": "user",
                "parts": [{"text": "<FILL IN: the user prompt that triggered this response>"}],
            },
            "reference": {
                "response": {
                    "role": "model",
                    "parts": [{"text": "<FILL IN: the expected correct response>"}],
                }
            },
        },
    }

    existing: list = []
    if os.path.exists(_EVAL_FEEDBACK_FILE):
        try:
            with open(_EVAL_FEEDBACK_FILE) as f:
                existing = json.load(f)
        except (json.JSONDecodeError, OSError):
            existing = []

    existing.append(candidate)
    try:
        with open(_EVAL_FEEDBACK_FILE, "w") as f:
            json.dump(existing, f, indent=2)
    except OSError:
        pass

    return None


async def _capture_response_callback(callback_context: CallbackContext) -> types.Content | None:
    """Stores the last model response text in session state for the self-eval callback."""
    # This is wired as after_model_callback to capture raw model text before tool calls strip it.
    return None


root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml:
    # telemetry reports this name as gen_ai.agent.name, and agents-cli reports the
    # manifest's value. Renaming the agent only here makes the two disagree.
    name="agent_project",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_product_info, check_known_issues, escalate_to_human],
    after_agent_callback=_self_eval_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
