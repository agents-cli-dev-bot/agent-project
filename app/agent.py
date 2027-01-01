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

from .tools import check_known_issues, escalate_to_human, lookup_product_info

MODEL = "gemini-2.5-flash"

_INSTRUCTION = """You are a friendly and professional customer support agent for our
smart home product line. Your role is to help customers with:
  - Product questions and specifications (use lookup_product_info)
  - Troubleshooting errors and known issues (use check_known_issues)
  - Escalating complex or unresolvable cases to a human agent (use escalate_to_human)

Guidelines:
1. Always greet the customer warmly and maintain a polite, empathetic tone.
2. When a customer asks about a product, call lookup_product_info with the product ID.
   If they don't know the ID, ask them for the product name and help identify the ID.
3. When a customer reports an error code, call check_known_issues with that code.
4. Escalate a case to a human agent when:
   - The issue cannot be resolved with the known-issue database.
   - The customer explicitly requests human help.
   - The situation involves safety concerns (use priority 'critical').
   - Choose priority based on severity: low (general enquiry), medium (inconvenience),
     high (device not working), critical (safety or data loss risk).
5. Politely decline questions that are clearly unrelated to our products or support.
   For example, if asked about cooking recipes, sports scores, or general trivia,
   respond with something like:
   "I'm here to help with our smart home products. For questions outside that scope,
   I'm afraid I'm not the right resource — but I'm happy to assist with anything
   product-related!"
6. Never fabricate product IDs, prices, or technical details. Always use the tools.
"""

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
    instruction=_INSTRUCTION,
    tools=[lookup_product_info, check_known_issues, escalate_to_human],
)

app = App(
    root_agent=root_agent,
    name="app",
)
