"""Final response node - promotes the validated draft to the final output."""


def generate_response(state: dict) -> dict:
    """Set the supervisor-validated draft as the final customer response."""
    print("\n" + "-" * 70)
    print("NODE: generate_response")
    print("-" * 70)

    final = state.get("draft_response", "")

    print(f"  Final Response: {final[:200]}...")

    return {"final_response": final}
