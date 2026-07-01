"""
Shared state definition for the customer support workflow.
"""

from typing import TypedDict, Optional


class CustomerSupportState(TypedDict):
    """State that gets passed between all nodes in the workflow."""

    customer_name: str
    customer_id: str
    customer_query: str
    is_memory_recall: bool
    conversation_history: list
    detected_intent: str        # Sales, Technical, Billing, or Account
    assigned_department: str
    retrieved_context: str      # RAG chunks injected here
    draft_response: str
    needs_human_approval: bool
    human_approval_status: str  # pending / approved / rejected / not_required
    supervisor_feedback: str
    final_response: str
