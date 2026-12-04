"""Code metric: tool_trajectory_avg_f1.

Compares the set of tool names the agent actually called against the
expected_tool_calls list on each eval case, and returns an F1 score (0–1).
"""


def evaluate(instance):
    expected = set(instance.get("expected_tool_calls") or [])

    agent_data = instance.get("agent_data") or {}
    actual = set()
    for turn in agent_data.get("turns", []):
        for event in turn.get("events", []):
            content = event.get("content") or {}
            for part in content.get("parts") or []:
                fc = part.get("functionCall") or part.get("function_call")
                if fc and fc.get("name"):
                    actual.add(fc["name"])

    if not expected and not actual:
        return {"score": 1.0, "explanation": "No tools expected and none called — correct."}

    if not expected and actual:
        return {
            "score": 0.0,
            "explanation": f"No tools expected but agent called: {sorted(actual)}",
        }

    if expected and not actual:
        return {
            "score": 0.0,
            "explanation": f"Expected {sorted(expected)} but no tools were called.",
        }

    true_positives = len(expected & actual)
    precision = true_positives / len(actual)
    recall = true_positives / len(expected)

    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)

    return {
        "score": round(f1, 3),
        "explanation": (
            f"Expected={sorted(expected)} Actual={sorted(actual)} "
            f"P={precision:.2f} R={recall:.2f} F1={f1:.2f}"
        ),
    }
