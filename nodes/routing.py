"""Routing functions used by the workflow's conditional edges."""


def route_memory_or_classify(state: dict) -> str:
    """Route to memory retrieval or intent classification."""
    if state.get("is_memory_recall", False):
        print("  [Routing] -> retrieve_memory (memory recall detected)")
        return "retrieve_memory"
    else:
        print("  [Routing] -> classify_intent (standard query)")
        return "classify_intent"


def department_routing(state: dict) -> dict:
    """Confirm department assignment before moving to RAG retrieval."""
    print("\n" + "-" * 70)
    print("NODE: department_routing")
    print("-" * 70)
    dept = state.get("assigned_department", "Unknown")
    print(f"  Routing request to: {dept}")
    return {}


def route_to_department_agent(state: dict) -> str:
    """Pick the right agent node based on detected intent."""
    intent = state.get("detected_intent", "Sales")
    routing_map = {
        "Sales": "sales_agent",
        "Technical": "technical_agent",
        "Billing": "billing_agent",
        "Account": "account_agent",
    }
    target = routing_map.get(intent, "sales_agent")
    print(f"  [Routing] -> {target} (intent: {intent})")
    return target


def route_human_approval(state: dict) -> str:
    """Check if the request needs human approval before proceeding."""
    if state.get("needs_human_approval", False):
        print("  [Routing] -> human_approval (high-risk request detected)")
        return "human_approval"
    else:
        print("  [Routing] -> supervisor_validation (no approval needed)")
        return "supervisor_validation"
