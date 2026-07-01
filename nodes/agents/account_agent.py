"""Account support agent - handles password resets, profile updates, and activation."""

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import os

# Queries containing these words get flagged for human review
HIGH_RISK_KEYWORDS = [
    "refund", "cancel", "cancellation", "close account", "account closure",
    "deactivate", "delete account",
    "compensation", "escalate", "escalation", "manager",
]


def account_agent(state: dict) -> dict:
    """Draft a response about account issues using RAG context."""
    print("\n" + "-" * 70)
    print("NODE: account_agent")
    print("-" * 70)

    llm_model = os.environ.get("OLLAMA_LLM_MODEL", "gemma3:4b")
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

    llm = ChatOllama(model=llm_model, base_url=base_url, temperature=0)

    query = state.get("customer_query", "")
    context = state.get("retrieved_context", "")

    system_prompt = """You are the Account Support Agent for ABC Technologies.
Your role is to answer customer questions about password resets, profile updates,
and account activation or deactivation.

Use ONLY the following retrieved document context to answer the customer's question.
If the context does not contain the answer, say so honestly.
Provide step-by-step instructions when applicable.
Be professional, clear, and helpful.

Retrieved Document Context:
{context}"""

    messages = [
        SystemMessage(content=system_prompt.format(context=context)),
        HumanMessage(content=f"Customer query: {query}"),
    ]

    response = llm.invoke(messages)
    draft = response.content.strip()

    # Check if approval is needed
    query_lower = query.lower()
    needs_approval = any(kw in query_lower for kw in HIGH_RISK_KEYWORDS)

    print(f"  Department        : Account Support")
    print(f"  Draft Response    : {draft[:150]}...")
    print(f"  Needs Approval?   : {needs_approval}")

    return {
        "draft_response": draft,
        "needs_human_approval": needs_approval,
        "human_approval_status": "pending" if needs_approval else "not_required",
    }
