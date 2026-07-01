"""Entry point node - accepts the customer query and sets up default state."""


def receive_query(state: dict) -> dict:
    """Log incoming query and initialize all state fields with defaults."""
    print("\n" + "=" * 70)
    print("NODE: receive_query")
    print("=" * 70)
    print(f"  Customer Name : {state.get('customer_name', 'Unknown')}")
    print(f"  Customer ID   : {state.get('customer_id', 'Unknown')}")
    print(f"  Query         : {state.get('customer_query', '')}")

    return {
        "customer_name": state.get("customer_name", "Unknown"),
        "customer_id": state.get("customer_id", "unknown"),
        "customer_query": state.get("customer_query", ""),
        "is_memory_recall": False,
        "conversation_history": [],
        "detected_intent": "",
        "assigned_department": "",
        "retrieved_context": "",
        "draft_response": "",
        "needs_human_approval": False,
        "human_approval_status": "not_required",
        "supervisor_feedback": "",
        "final_response": "",
    }
