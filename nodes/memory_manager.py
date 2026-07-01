"""
Memory manager nodes - retrieve past conversations and store new ones.

Uses SQLite for persistence. MemorySaver is only for HITL checkpointing.
"""

from memory.sqlite_memory import store_conversation, retrieve_conversation_history
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import os


def retrieve_memory(state: dict) -> dict:
    """Fetch previous conversations from SQLite and summarize them via LLM."""
    print("\n" + "-" * 70)
    print("NODE: retrieve_memory")
    print("-" * 70)

    customer_id = state.get("customer_id", "")
    history = retrieve_conversation_history(customer_id)

    print(f"  Customer ID       : {customer_id}")
    print(f"  Records Found     : {len(history)}")

    if history:
        # Format history for the LLM
        history_text = ""
        for i, record in enumerate(history, 1):
            history_text += (
                f"\nInteraction {i}:\n"
                f"  Query      : {record['customer_query']}\n"
                f"  Department : {record['assigned_department']}\n"
                f"  Response   : {record['final_response']}\n"
                f"  Time       : {record['timestamp']}\n"
            )

        # Ask the LLM to produce a friendly summary
        llm_model = os.environ.get("OLLAMA_LLM_MODEL", "gemma3:4b")
        base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        llm = ChatOllama(model=llm_model, base_url=base_url, temperature=0)

        system_prompt = """You are a customer support assistant for ABC Technologies.
The customer is asking about their previous support interactions.
Based on the conversation history below, provide a clear and helpful summary
of their previous issues and how they were resolved.

Conversation History:
{history}"""

        messages = [
            SystemMessage(content=system_prompt.format(history=history_text)),
            HumanMessage(content=f"Customer query: {state.get('customer_query', '')}"),
        ]

        response = llm.invoke(messages)
        draft = response.content.strip()

        print(f"  Draft Response    : {draft[:150]}...")
    else:
        draft = ("I don't have any previous support interactions on record for you. "
                 "This appears to be your first time contacting ABC Technologies support. "
                 "How can I assist you today?")
        history_text = ""
        print("  No previous conversations found.")

    return {
        "conversation_history": history,
        "draft_response": draft,
        "retrieved_context": history_text if history else "No previous conversations found.",
        "detected_intent": "Memory Recall",
        "assigned_department": "Memory Recall",
    }


def store_memory(state: dict) -> dict:
    """Save the completed interaction to SQLite."""
    print("\n" + "-" * 70)
    print("NODE: store_memory")
    print("-" * 70)

    store_conversation(state)

    print(f"  Stored interaction for: {state.get('customer_name', 'Unknown')}")
    print(f"  Department: {state.get('assigned_department', 'N/A')}")

    return {}
