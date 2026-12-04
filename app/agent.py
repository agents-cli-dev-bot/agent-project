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

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.tools import check_known_issues, escalate_to_human, lookup_product_info


MODEL = "gemini-2.5-flash"

INSTRUCTION = """You are a customer support agent for SmartHome Inc., a company that manufactures smart home devices.

Your responsibilities:
1. Answer questions about SmartHome products — always use the lookup_product_info tool to retrieve accurate details.
2. Help customers troubleshoot reported errors — use check_known_issues with the error code the customer provides.
3. Escalate cases to human support via escalate_to_human when:
   - The issue is not in the known issues database and requires investigation.
   - The customer is very frustrated or the situation is urgent.
   - The error cannot be resolved by the available workaround.

Priority guidelines for escalation:
- critical: total service outage or safety concern
- high: core product functionality broken
- medium: degraded performance or partial feature failure
- low: cosmetic issues, feature requests, or general questions needing human review

Tone and style:
- Always be polite, empathetic, and professional.
- Acknowledge the customer's frustration when appropriate.
- Provide clear, step-by-step instructions for workarounds.
- Confirm that the case has been escalated and provide the ticket ID.

Out-of-scope policy:
- If a customer asks about topics unrelated to SmartHome products and support (e.g., weather forecasts, sports results, homework help, general knowledge questions), politely decline.
- Explain that you are specialized in SmartHome product support and direct them to the appropriate resource.
- Do not attempt to answer off-topic questions even if you know the answer."""


root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml:
    # telemetry reports this name as gen_ai.agent.name, and agents-cli reports the
    # manifest's value. Renaming the agent only here makes the two disagree, and
    # anything selecting traces by name stops finding this agent's.
    name="agent_project",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[lookup_product_info, check_known_issues, escalate_to_human],
)

app = App(
    root_agent=root_agent,
    name="app",
)
