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

import uuid

_PRODUCT_CATALOG: dict[str, dict] = {
    "P-001": {
        "name": "CloudSync Pro",
        "description": "Enterprise-grade cloud synchronization and backup solution.",
        "version": "4.2.1",
        "support_url": "https://support.example.com/cloudsync-pro",
    },
    "P-002": {
        "name": "DataVault Lite",
        "description": "Lightweight encrypted data storage for small teams.",
        "version": "2.0.0",
        "support_url": "https://support.example.com/datavault-lite",
    },
    "P-003": {
        "name": "StreamEdge Analytics",
        "description": "Real-time streaming analytics platform with dashboard builder.",
        "version": "1.5.3",
        "support_url": "https://support.example.com/streamedge",
    },
}

_KNOWN_ISSUES: dict[str, dict] = {
    "ERR-500": {
        "title": "Internal Server Error on Login",
        "description": "Users receive a 500 error when attempting to log in after a password reset.",
        "resolution": "Clear browser cookies and cache, then retry. If the issue persists, contact support with your user ID.",
    },
    "ERR-401": {
        "title": "Unauthorized — Token Expired",
        "description": "API tokens expire after 24 hours causing 401 responses.",
        "resolution": "Refresh your API token via Settings > API Keys > Regenerate Token.",
    },
    "ERR-404": {
        "title": "Resource Not Found",
        "description": "The requested resource does not exist or was deleted.",
        "resolution": "Verify the resource ID and that you have access to the correct environment (dev/stg/prd).",
    },
    "ERR-429": {
        "title": "Rate Limit Exceeded",
        "description": "Too many requests sent in a short time window.",
        "resolution": "Implement exponential backoff in your client. Contact sales to upgrade your rate limit tier.",
    },
}

_VALID_PRIORITIES = {"low", "medium", "high", "critical"}


def lookup_product_info(product_id: str) -> dict:
    """Looks up product information by product ID.

    Args:
        product_id: The unique identifier of the product (e.g. 'P-001').

    Returns:
        A dict with product details, or an error/not_found status.
    """
    if not product_id or not product_id.strip():
        return {"status": "error", "message": "Invalid product_id: value cannot be empty."}

    pid = product_id.strip().upper()
    product = _PRODUCT_CATALOG.get(pid)
    if product is None:
        return {
            "status": "not_found",
            "message": f"Product '{pid}' not found in catalog. Known products: {', '.join(_PRODUCT_CATALOG)}.",
        }
    return {
        "status": "success",
        "product_id": pid,
        "name": product["name"],
        "description": product["description"],
        "version": product["version"],
        "support_url": product["support_url"],
    }


def check_known_issues(error_code: str) -> dict:
    """Checks for a known issue matching the given error code.

    Args:
        error_code: The error code to look up (e.g. 'ERR-500').

    Returns:
        A dict with known issue details, or an error/not_found status.
    """
    if not error_code or not error_code.strip():
        return {"status": "error", "message": "Invalid error_code: value cannot be empty."}

    code = error_code.strip().upper()
    issue = _KNOWN_ISSUES.get(code)
    if issue is None:
        return {
            "status": "not_found",
            "message": (
                f"No known issue found for error code '{code}'. "
                f"Known codes: {', '.join(_KNOWN_ISSUES)}."
            ),
        }
    return {
        "status": "found",
        "error_code": code,
        "title": issue["title"],
        "description": issue["description"],
        "resolution": issue["resolution"],
    }


def escalate_to_human(case_summary: str, priority: str) -> dict:
    """Escalates a support case to a human agent.

    Args:
        case_summary: A brief description of the customer's issue.
        priority: Urgency level — must be one of: low, medium, high, critical.

    Returns:
        A dict with the new ticket details, or an error status.
    """
    if not case_summary or not case_summary.strip():
        return {"status": "error", "message": "case_summary cannot be empty."}

    p = priority.strip().lower() if priority else ""
    if p not in _VALID_PRIORITIES:
        return {
            "status": "error",
            "message": (
                f"Invalid priority '{priority}'. Must be one of: "
                + ", ".join(sorted(_VALID_PRIORITIES))
                + "."
            ),
        }

    ticket_id = f"TICKET-{uuid.uuid4().hex[:8].upper()}"
    return {
        "status": "escalated",
        "ticket_id": ticket_id,
        "priority": p,
        "message": (
            f"Your case has been escalated (priority: {p}). "
            f"A support agent will contact you. Ticket ID: {ticket_id}."
        ),
    }
