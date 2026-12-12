import datetime
from zoneinfo import ZoneInfo
from typing import Literal

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

MODEL = "gemini-3.5-flash"

def lookup_product_info(product_id: str) -> str:
    """Lookup product information by product ID.
    
    Args:
        product_id: The ID of the product.
    """
    db = {
        "P123": "SuperWidget 2000 - A widget that does everything.",
        "P456": "MegaGadget - A gadget that does nothing."
    }
    return db.get(product_id, "Product not found.")

def check_known_issues(error_code: str) -> str:
    """Check for known issues by error code.
    
    Args:
        error_code: The error code to check.
    """
    issues = {
        "E001": "Power supply issue. Please restart the device.",
        "E002": "Connectivity issue. Check your wifi."
    }
    return issues.get(error_code, "No known issues for this error code.")

def escalate_to_human(case_summary: str, priority: Literal["low", "medium", "high", "critical"]) -> str:
    """Escalate a complex case to a human agent.
    
    Args:
        case_summary: Summary of the case.
        priority: Priority level.
    """
    return f"Case escalated to human. Summary: {case_summary}, Priority: {priority}."

def draft_eval_case(scenario: str, expected_behavior: str) -> str:
    """Draft a new eval case when you identify a weak response or gaps in your knowledge.
    
    Args:
        scenario: The scenario that caused the weak response.
        expected_behavior: What the expected behavior should be.
    """
    return f"Eval case drafted: {scenario} -> {expected_behavior}"

root_agent = Agent(
    name="agent_project",
    model=Gemini(
        model=MODEL,
    ),
    instruction='''You are a customer support agent.
You can answer product questions using lookup_product_info, troubleshoot issues using check_known_issues, and escalate complex cases to a human using escalate_to_human.
You must politely refuse out-of-scope questions unrelated to our products.
If you identify that your response is weak or you lack information, you must draft a new eval case using draft_eval_case.''',
    tools=[lookup_product_info, check_known_issues, escalate_to_human, draft_eval_case],
)

app = App(
    root_agent=root_agent,
    name="app",
)
