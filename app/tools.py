"""Customer support tools for the agent."""

from typing import Literal

PRODUCT_CATALOG = {
    "PROD-001": {
        "name": "SmartHome Hub Pro",
        "description": "Central smart home controller supporting 200+ devices.",
        "version": "3.2.1",
        "supported_protocols": ["Zigbee", "Z-Wave", "Wi-Fi", "Bluetooth"],
        "warranty": "2 years",
        "price": "$149.99",
    },
    "PROD-002": {
        "name": "SmartSensor Motion",
        "description": "PIR motion sensor with 120° detection range and 10m range.",
        "version": "1.5.0",
        "supported_protocols": ["Zigbee"],
        "warranty": "1 year",
        "price": "$29.99",
    },
    "PROD-003": {
        "name": "SmartPlug Energy",
        "description": "Wi-Fi smart plug with energy monitoring and scheduling.",
        "version": "2.1.3",
        "supported_protocols": ["Wi-Fi"],
        "warranty": "1 year",
        "price": "$19.99",
    },
    "PROD-004": {
        "name": "SmartCamera 4K",
        "description": "Indoor/outdoor 4K security camera with AI motion detection.",
        "version": "1.0.8",
        "supported_protocols": ["Wi-Fi"],
        "warranty": "2 years",
        "price": "$89.99",
    },
}

KNOWN_ISSUES = {
    "E001": {
        "title": "Hub offline after firmware update",
        "description": "SmartHome Hub Pro may appear offline after a firmware update.",
        "resolution": "Power-cycle the hub by unplugging for 30 seconds, then reconnect. If the issue persists after three attempts, perform a factory reset by holding the reset button for 10 seconds.",
        "affected_products": ["PROD-001"],
        "severity": "medium",
    },
    "E002": {
        "title": "Motion sensor false triggers",
        "description": "SmartSensor Motion may trigger falsely when ambient temperature is above 35°C.",
        "resolution": "Reduce sensitivity in the SmartHome app: Settings > Devices > [sensor name] > Sensitivity > Low. Alternatively, relocate the sensor away from heat sources.",
        "affected_products": ["PROD-002"],
        "severity": "low",
    },
    "E003": {
        "title": "SmartPlug unresponsive after power outage",
        "description": "SmartPlug Energy may lose Wi-Fi credentials after a power outage.",
        "resolution": "Open the SmartHome app, navigate to Devices, tap the plug, and select 'Reconnect to Wi-Fi'. Enter your credentials when prompted.",
        "affected_products": ["PROD-003"],
        "severity": "medium",
    },
    "E004": {
        "title": "Camera night vision flickering",
        "description": "SmartCamera 4K night-vision mode may flicker in environments with mixed lighting.",
        "resolution": "Disable auto-IR mode: Camera Settings > Night Vision > Manual > IR On. If flickering continues, update firmware to v1.0.8 or later.",
        "affected_products": ["PROD-004"],
        "severity": "low",
    },
    "E005": {
        "title": "Hub drops all device connections",
        "description": "Critical bug causing SmartHome Hub Pro to drop all device connections requiring a full re-pairing.",
        "resolution": "This is a known critical issue. Please escalate to engineering support immediately with your hub serial number and firmware version.",
        "affected_products": ["PROD-001"],
        "severity": "critical",
    },
}


def lookup_product_info(product_id: str) -> dict:
    """Look up detailed information about a product by its ID.

    Args:
        product_id: The product identifier (e.g. 'PROD-001').

    Returns:
        A dict with product details, or an error message if not found.
    """
    product = PRODUCT_CATALOG.get(product_id.upper())
    if not product:
        available = ", ".join(PRODUCT_CATALOG.keys())
        return {
            "found": False,
            "error": f"Product '{product_id}' not found. Available products: {available}",
        }
    return {"found": True, "product_id": product_id.upper(), **product}


def check_known_issues(error_code: str) -> dict:
    """Check if an error code matches a known issue and retrieve its resolution.

    Args:
        error_code: The error code reported by the user (e.g. 'E001').

    Returns:
        A dict with issue details and resolution steps, or not-found info.
    """
    issue = KNOWN_ISSUES.get(error_code.upper())
    if not issue:
        available = ", ".join(KNOWN_ISSUES.keys())
        return {
            "found": False,
            "error": f"Error code '{error_code}' not found in known issues. Known codes: {available}",
        }
    return {"found": True, "error_code": error_code.upper(), **issue}


def escalate_to_human(
    case_summary: str,
    priority: Literal["low", "medium", "high", "critical"],
) -> dict:
    """Escalate a customer support case to a human agent.

    Use this when the issue is too complex to resolve automatically, requires
    account-level access, involves billing, or is a critical/safety concern.

    Args:
        case_summary: A concise summary of the customer's issue and steps already tried.
        priority: Urgency level — 'low', 'medium', 'high', or 'critical'.

    Returns:
        A dict with the escalation ticket details.
    """
    valid_priorities = {"low", "medium", "high", "critical"}
    if priority not in valid_priorities:
        return {
            "success": False,
            "error": f"Invalid priority '{priority}'. Must be one of: {', '.join(sorted(valid_priorities))}.",
        }

    sla_hours = {"low": 48, "medium": 24, "high": 4, "critical": 1}
    ticket_id = f"TKT-{hash(case_summary) % 900000 + 100000}"

    return {
        "success": True,
        "ticket_id": ticket_id,
        "priority": priority,
        "sla_hours": sla_hours[priority],
        "message": (
            f"Case escalated successfully (ticket {ticket_id}). "
            f"A human agent will contact the customer within {sla_hours[priority]} hour(s). "
            f"Priority: {priority.upper()}."
        ),
        "case_summary": case_summary,
    }
