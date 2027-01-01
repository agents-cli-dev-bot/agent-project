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

"""Customer support tools with realistic stub data."""

_PRODUCT_CATALOG = {
    "P001": {
        "name": "SmartHome Hub Pro",
        "description": "Central hub for all your smart home devices.",
        "specs": "Wi-Fi 6, Zigbee 3.0, Z-Wave Plus, Bluetooth 5.2, 4 USB-A ports.",
        "price": "$149.99",
        "warranty": "2 years",
    },
    "P002": {
        "name": "EcoSmart Thermostat",
        "description": "Energy-saving smart thermostat with AI scheduling.",
        "specs": "Touch display, HVAC compatible, geofencing, 7-day scheduling.",
        "price": "$89.99",
        "warranty": "1 year",
    },
    "P003": {
        "name": "SecureCam 4K Outdoor",
        "description": "Weatherproof 4K security camera with night vision.",
        "specs": "4K UHD, 160° FOV, IP66 rated, 30m night vision, cloud + local storage.",
        "price": "$199.99",
        "warranty": "2 years",
    },
    "P004": {
        "name": "SmartPlug Mini",
        "description": "Compact smart plug with energy monitoring.",
        "specs": "15A max, energy usage tracking, voice assistant compatible.",
        "price": "$24.99",
        "warranty": "1 year",
    },
}

_KNOWN_ISSUES = {
    "E001": {
        "title": "Hub offline after firmware update",
        "description": "SmartHome Hub Pro may go offline after applying firmware v3.2.x.",
        "resolution": (
            "1. Power-cycle the hub (unplug for 30 seconds). "
            "2. If it stays offline, hold the reset button for 10 seconds to restore the "
            "previous firmware. 3. Contact support if the issue persists."
        ),
        "severity": "high",
    },
    "E002": {
        "title": "Thermostat not syncing schedule",
        "description": "EcoSmart Thermostat may stop syncing schedules after app update 4.1.",
        "resolution": (
            "1. Open the app, go to Settings → Thermostat → Re-sync Schedule. "
            "2. If unavailable, uninstall and reinstall the app. "
            "3. Log back in and re-enter the schedule."
        ),
        "severity": "medium",
    },
    "E003": {
        "title": "Camera night vision flickering",
        "description": "SecureCam 4K may exhibit night-vision flickering in cold weather (<5 °C).",
        "resolution": (
            "A firmware fix (v2.4.1) is available. Update via the app under "
            "Camera Settings → Firmware. The update takes ~5 minutes and the camera "
            "will restart automatically."
        ),
        "severity": "low",
    },
    "E004": {
        "title": "SmartPlug unresponsive after power outage",
        "description": "SmartPlug Mini may become unresponsive if power is restored abruptly.",
        "resolution": (
            "1. Unplug the SmartPlug for 10 seconds and replug it. "
            "2. If it does not appear in the app within 2 minutes, use the app's "
            "'Add Device' flow to re-pair it (your settings will be preserved)."
        ),
        "severity": "medium",
    },
}

_ESCALATION_STORE: list[dict] = []
_TICKET_COUNTER = 1000

VALID_PRIORITIES = {"low", "medium", "high", "critical"}


def lookup_product_info(product_id: str) -> str:
    """Look up product information by product ID.

    Args:
        product_id: The unique product identifier (e.g. 'P001').

    Returns:
        A string with product details, or an error message if the product is unknown.
    """
    product_id = product_id.strip().upper()
    product = _PRODUCT_CATALOG.get(product_id)
    if not product:
        known = ", ".join(sorted(_PRODUCT_CATALOG.keys()))
        return (
            f"No product found with ID '{product_id}'. "
            f"Available product IDs are: {known}."
        )
    return (
        f"Product: {product['name']}\n"
        f"Description: {product['description']}\n"
        f"Specs: {product['specs']}\n"
        f"Price: {product['price']}\n"
        f"Warranty: {product['warranty']}"
    )


def check_known_issues(error_code: str) -> str:
    """Check for a known issue by error code.

    Args:
        error_code: The error code reported by the user (e.g. 'E001').

    Returns:
        A string with the known issue details and resolution steps,
        or a message indicating no known issue was found.
    """
    error_code = error_code.strip().upper()
    issue = _KNOWN_ISSUES.get(error_code)
    if not issue:
        return (
            f"No known issue found for error code '{error_code}'. "
            "Please describe the problem in detail so I can assist further."
        )
    return (
        f"Known Issue — {issue['title']} (severity: {issue['severity']})\n"
        f"Description: {issue['description']}\n"
        f"Resolution: {issue['resolution']}"
    )


def escalate_to_human(case_summary: str, priority: str) -> str:
    """Escalate a support case to a human agent.

    Args:
        case_summary: A concise description of the issue and what has been tried.
        priority: Urgency level — must be one of: low, medium, high, critical.

    Returns:
        A confirmation string with the assigned ticket reference,
        or an error message if the priority is invalid.
    """
    global _TICKET_COUNTER

    priority = priority.strip().lower()
    if priority not in VALID_PRIORITIES:
        return (
            f"Invalid priority '{priority}'. "
            f"Valid values are: {', '.join(sorted(VALID_PRIORITIES))}."
        )

    _TICKET_COUNTER += 1
    ticket_id = f"TKT-{_TICKET_COUNTER}"
    _ESCALATION_STORE.append(
        {"ticket_id": ticket_id, "priority": priority, "summary": case_summary}
    )
    sla = {"low": "5 business days", "medium": "2 business days",
           "high": "4 hours", "critical": "1 hour"}[priority]
    return (
        f"Case escalated successfully. Ticket ID: {ticket_id}. "
        f"Priority: {priority}. A human agent will follow up within {sla}. "
        "Please keep this ticket ID for your records."
    )
