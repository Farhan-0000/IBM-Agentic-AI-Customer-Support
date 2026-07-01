"""Intent classification - categorizes queries into Sales, Technical, Billing, or Account."""

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import os

# Keywords that signal the user is asking about past interactions
MEMORY_RECALL_KEYWORDS = [
    "previous issue",
    "previous support",
    "previous query",
    "previous conversation",
    "last issue",
    "last time",
    "my history",
    "past issue",
    "past support",
    "what was my",
    "do you remember",
]


def check_memory_recall(state: dict) -> dict:
    """Check if the query is asking about past conversations."""
    query_lower = state.get("customer_query", "").lower()
    is_recall = any(keyword in query_lower for keyword in MEMORY_RECALL_KEYWORDS)

    print("\n" + "-" * 70)
    print("NODE: check_memory_recall")
    print("-" * 70)
    print(f"  Query          : {state.get('customer_query', '')}")
    print(f"  Memory Recall? : {is_recall}")

    return {"is_memory_recall": is_recall}


def classify_intent(state: dict) -> dict:
    """Use the LLM to classify the query into one of four departments."""
    print("\n" + "-" * 70)
    print("NODE: classify_intent")
    print("-" * 70)

    llm_model = os.environ.get("OLLAMA_LLM_MODEL", "gemma3:4b")
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

    llm = ChatOllama(model=llm_model, base_url=base_url, temperature=0)

    # LLM should respond with just the department name
    system_prompt = """You are an intent classifier for ABC Technologies customer support.
Classify the customer query into exactly one of these four departments:
- Sales (for product information, subscription plans, pricing details)
- Technical (for application errors, installation issues, login problems, configuration issues)
- Billing (for invoice requests, payment issues, refund requests)
- Account (for password reset, profile updates, account activation or deactivation)

Respond with ONLY the department name: Sales, Technical, Billing, or Account.
Do not include any other text, explanation, or punctuation."""

    query = state.get("customer_query", "")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Customer query: {query}"),
    ]

    response = llm.invoke(messages)
    intent = response.content.strip()

    # Match against valid intents, default to Sales
    valid_intents = ["Sales", "Technical", "Billing", "Account"]
    matched_intent = "Sales"
    for valid in valid_intents:
        if valid.lower() in intent.lower():
            matched_intent = valid
            break

    print(f"  Detected Intent      : {matched_intent}")
    print(f"  Assigned Department  : {matched_intent} Support")

    return {
        "detected_intent": matched_intent,
        "assigned_department": f"{matched_intent} Support",
    }
