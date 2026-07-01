"""Supervisor agent - reviews and polishes every response before it reaches the customer."""

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import os


def supervisor_validation(state: dict) -> dict:
    """Review the draft response for quality and rewrite if needed."""
    print("\n" + "-" * 70)
    print("NODE: supervisor_validation")
    print("-" * 70)

    llm_model = os.environ.get("OLLAMA_LLM_MODEL", "gemma3:4b")
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

    llm = ChatOllama(model=llm_model, base_url=base_url, temperature=0)

    query = state.get("customer_query", "")
    draft = state.get("draft_response", "")
    context = state.get("retrieved_context", "")
    is_memory_recall = state.get("is_memory_recall", False)

    system_prompt = """You are the Supervisor Agent for ABC Technologies Customer Support.
Your job is to review a draft response before it is sent to the customer.

Review the draft response against these criteria:
1. CORRECTNESS: Does the response accurately address the customer's query?
2. COMPLETENESS: Does it include all relevant information from the context?
3. CLARITY: Is it professionally written and easy to understand?
4. CONTEXT USAGE: Has the retrieved document context been properly used?

If the draft response is good, return it as-is with minor polish.
If it needs improvement, rewrite it to be better.

Always return ONLY the final improved response text. Do not include meta-commentary.

Customer Query: {query}

Retrieved Context:
{context}

Draft Response to Review:
{draft}"""

    messages = [
        SystemMessage(content=system_prompt.format(
            query=query, context=context, draft=draft
        )),
        HumanMessage(content="Please review and improve this response if needed."),
    ]

    response = llm.invoke(messages)
    validated_response = response.content.strip()

    if is_memory_recall:
        feedback = "Reviewed memory recall response for accuracy and completeness."
    else:
        feedback = "Reviewed draft response for correctness, completeness, clarity, and context usage."

    print(f"  Supervisor Feedback : {feedback}")
    print(f"  Validated Response  : {validated_response[:150]}...")

    return {
        "draft_response": validated_response,
        "supervisor_feedback": feedback,
    }
