"""
Human-in-the-loop approval node.

Pauses the workflow for high-risk requests (refunds, cancellations, etc.)
using LangGraph's interrupt(). Resumes when a supervisor approves or rejects.
"""

from langgraph.types import interrupt


def human_approval(state: dict) -> dict:
    """Pause execution and wait for supervisor to approve or reject."""
    print("\n" + "-" * 70)
    print("NODE: human_approval")
    print("-" * 70)
    print(f"  [!] HIGH-RISK REQUEST DETECTED")
    print(f"  Customer Query    : {state.get('customer_query', '')}")
    print(f"  Department        : {state.get('assigned_department', '')}")
    print(f"  Draft Response    : {state.get('draft_response', '')[:200]}...")
    print()
    print("  Pausing workflow for human supervisor approval...")

    # This halts the graph until Command(resume=...) is called
    approval_decision = interrupt({
        "message": "Human supervisor approval required for high-risk request.",
        "customer_query": state.get("customer_query", ""),
        "department": state.get("assigned_department", ""),
        "draft_response": state.get("draft_response", ""),
        "action_required": "Please approve or reject this response. "
                           "Respond with 'approve' or 'reject'.",
    })

    if isinstance(approval_decision, str):
        decision = approval_decision.strip().lower()
    else:
        decision = str(approval_decision).strip().lower()

    is_approved = "approve" in decision

    status = "approved" if is_approved else "rejected"
    print(f"\n  Human Decision    : {status.upper()}")

    return {"human_approval_status": status}
