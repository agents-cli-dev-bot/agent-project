"""Customer support tools for SmartHome Inc."""

import random
import string


def lookup_product_info(product_id: str) -> dict:
    """Looks up product information by product ID.

    Args:
        product_id: The unique product identifier (e.g., PROD-001).

    Returns:
        A dict with 'found' (bool) and either 'product' details or an error 'message'.
    """
    products = {
        "PROD-001": {
            "id": "PROD-001",
            "name": "SmartHome Hub Pro",
            "description": "Central hub for smart home devices. Supports up to 100 devices.",
            "category": "Smart Home",
            "status": "available",
            "price": 199.99,
            "features": ["WiFi 6", "Zigbee support", "Matter compatible", "Voice control"],
        },
        "PROD-002": {
            "id": "PROD-002",
            "name": "SmartSensor Motion",
            "description": "Wireless motion sensor for home automation.",
            "category": "Smart Home",
            "status": "available",
            "price": 29.99,
            "features": ["Battery powered", "120° detection angle", "30ft range"],
        },
        "PROD-003": {
            "id": "PROD-003",
            "name": "SmartPlug Energy Monitor",
            "description": "Smart plug with energy monitoring capabilities.",
            "category": "Smart Home",
            "status": "discontinued",
            "price": 19.99,
            "features": ["Energy monitoring", "Remote control", "Scheduling"],
        },
    }

    product = products.get(product_id.upper())
    if not product:
        return {
            "found": False,
            "message": f"No product found with ID '{product_id}'. Please check the product ID and try again.",
        }
    return {"found": True, "product": product}


def check_known_issues(error_code: str) -> dict:
    """Checks the known issues database by error code.

    Args:
        error_code: The error code reported by the customer (e.g., ERR-001).

    Returns:
        A dict with 'found' (bool) and either 'issue' details or an error 'message'.
    """
    known_issues = {
        "ERR-001": {
            "code": "ERR-001",
            "title": "Hub offline after firmware update",
            "description": "Some hubs go offline after the v3.2.1 firmware update.",
            "severity": "high",
            "workaround": (
                "Power cycle the hub by unplugging it for 30 seconds. "
                "If the issue persists, perform a factory reset by holding the reset button for 10 seconds."
            ),
            "status": "in_progress",
            "eta_fix": "2026-12-15",
        },
        "ERR-002": {
            "code": "ERR-002",
            "title": "Motion sensor false triggers",
            "description": "SmartSensor Motion may trigger false alerts in temperatures above 35°C.",
            "severity": "medium",
            "workaround": (
                "Move the sensor away from heat sources or direct sunlight. "
                "Adjust sensitivity settings in the app to 'Medium'."
            ),
            "status": "known",
            "eta_fix": "2027-01-10",
        },
        "ERR-003": {
            "code": "ERR-003",
            "title": "App login failure after password reset",
            "description": "Users may be unable to log in to the SmartHome app after a password reset.",
            "severity": "high",
            "workaround": "Clear the app cache, uninstall and reinstall the app, then try logging in again.",
            "status": "resolved",
            "eta_fix": None,
        },
    }

    issue = known_issues.get(error_code.upper())
    if not issue:
        return {
            "found": False,
            "message": (
                f"No known issue found for error code '{error_code}'. "
                "This may require escalation to our support team."
            ),
        }
    return {"found": True, "issue": issue}


def escalate_to_human(case_summary: str, priority: str) -> dict:
    """Escalates a support case to a human agent.

    Args:
        case_summary: A concise summary of the customer's issue.
        priority: Urgency level — one of: low, medium, high, critical.

    Returns:
        A dict with 'success' (bool), a 'ticket_id', and next-steps messaging.
    """
    valid_priorities = ["low", "medium", "high", "critical"]
    if priority.lower() not in valid_priorities:
        return {
            "success": False,
            "message": (
                f"Invalid priority '{priority}'. Must be one of: {', '.join(valid_priorities)}."
            ),
        }

    ticket_id = "TICKET-" + "".join(
        random.choices(string.ascii_uppercase + string.digits, k=8)
    )
    response_times = {
        "critical": "within 1 hour",
        "high": "within 4 hours",
        "medium": "within 24 hours",
        "low": "within 48 hours",
    }

    return {
        "success": True,
        "ticket_id": ticket_id,
        "priority": priority.lower(),
        "estimated_response_time": response_times[priority.lower()],
        "message": (
            f"Your case has been escalated to our human support team with '{priority}' priority. "
            f"Ticket ID: {ticket_id}. "
            f"A support agent will reach out {response_times[priority.lower()]}."
        ),
    }
