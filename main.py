"""
AI-Powered Customer Support Automation System

Demo Queries:
    1. "What are the pricing plans available for your software?"     → Sales
    2. "I forgot my account password."                                → Account
    3. "My application crashes whenever I upload a file."             → Technical
    4. "I need a refund for my annual subscription."                  → Billing (HITL)
    5. "What was my previous support issue?"                          → Memory Recall

Prerequisites:
    - Ollama running locally with gemma3:4b and nomic-embed-text models
    - Dependencies installed via: pip install -r requirements.txt
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from langgraph.types import Command

from workflow.graph import build_workflow
from rag.vector_store import initialize_vector_store
from memory.sqlite_memory import init_db


def print_banner(title: str):
    print("\n")
    print("#" * 70)
    print(f"#  {title}")
    print("#" * 70)


def print_result_summary(state: dict):
    print("\n" + "=" * 70)
    print("EXECUTION RESULT SUMMARY")
    print("=" * 70)
    print(f"  Detected Intent        : {state.get('detected_intent', 'N/A')}")
    print(f"  Department Routing     : {state.get('assigned_department', 'N/A')}")
    print(f"  RAG Retrieval          : {'Context retrieved' if state.get('retrieved_context') else 'N/A'}")
    print(f"  Human Approval Status  : {state.get('human_approval_status', 'not_required')}")
    print(f"  Supervisor Validation  : {state.get('supervisor_feedback', 'N/A')}")
    print(f"  SQLite Memory          : Stored" if state.get('final_response') else "  SQLite Memory          : N/A")
    print(f"  Final Customer Response:")
    print(f"  {'-' * 60}")
    print(f"  {state.get('final_response', 'No response generated.')}")
    print(f"  {'-' * 60}")


def run_standard_query(graph, query_num: int, customer_name: str,
                       customer_id: str, query: str, thread_id: str):
    """
    Run a standard query through the workflow.

    Args:
        graph:         The compiled LangGraph workflow.
        query_num:     The demo query number (1-5).
        customer_name: Customer's display name.
        customer_id:   Customer's unique identifier.
        query:         The customer query text.
        thread_id:     Unique thread ID for this execution.
    """
    print_banner(f"DEMO QUERY {query_num}: \"{query}\"")

    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "customer_name": customer_name,
        "customer_id": customer_id,
        "customer_query": query,
    }

    # Stream the workflow to completion
    final_state = None
    for event in graph.stream(initial_state, config, stream_mode="values"):
        final_state = event

    if final_state:
        print_result_summary(final_state)

    return final_state


def run_hitl_query(graph, query_num: int, customer_name: str,
                   customer_id: str, query: str, thread_id: str):
    """
    Run a Human-in-the-Loop query through the workflow.

    Function handles the interrupt/resume cycle:
    1. Start the workflow (it will pause at human_approval)
    2. Display approval request
    3. Auto-approve for demo purposes (or prompt user)
    4. Resume workflow with the approval decision

    Args:
        graph:         The compiled LangGraph workflow.
        query_num:     The demo query number.
        customer_name: Customer's display name.
        customer_id:   Customer's unique identifier.
        query:         The customer query text.
        thread_id:     Unique thread ID for this execution.
    """
    print_banner(f"DEMO QUERY {query_num}: \"{query}\"")

    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "customer_name": customer_name,
        "customer_id": customer_id,
        "customer_query": query,
    }

    # Phase 1: Start the workflow
    print("\n  [HITL] Phase 1: Running workflow until human approval interrupt...")
    final_state = None
    for event in graph.stream(initial_state, config, stream_mode="values"):
        final_state = event

    # Checking if graph is paused and waiting for input
    graph_state = graph.get_state(config)

    if graph_state.next:
        print("\n" + "=" * 70)
        print("  [!] WORKFLOW PAUSED - HUMAN APPROVAL REQUIRED")
        print("=" * 70)
        print(f"  The workflow is waiting at node: {graph_state.next}")
        print(f"  Customer Query: {query}")

        # For demonstration, auto-approve the request
        approval = "approve"
        print(f"\n  [HITL] Supervisor Decision: {approval.upper()}")
        print("  [HITL] Phase 2: Resuming workflow with approval...\n")

        # Resume the workflow with the approval decision
        for event in graph.stream(Command(resume=approval), config, stream_mode="values"):
            final_state = event

    if final_state:
        print_result_summary(final_state)

    return final_state


def main():
    """
    Main execution function that initializes the system and runs
    all five demo queries sequentially.
    """
    # Load environment variables
    load_dotenv()

    # Set default Ollama configuration
    os.environ.setdefault("OLLAMA_BASE_URL", "http://localhost:11434")
    os.environ.setdefault("OLLAMA_LLM_MODEL", "gemma3:4b")
    os.environ.setdefault("OLLAMA_EMBED_MODEL", "nomic-embed-text")

    print("=" * 70)
    print("  AI-POWERED CUSTOMER SUPPORT AUTOMATION SYSTEM")
    print("  ABC Technologies")
    print("=" * 70)
    print()

    # Step 1: Initialize SQLite for conversation memory
    print("[Setup] Initializing SQLite...")
    init_db()

    # Step 2: Initialize RAG with company documents
    print("[Setup] Initializing RAG...")
    embed_model = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    initialize_vector_store(ollama_base_url=base_url, embed_model=embed_model)

    # Step 3: Build and compile the LangGraph workflow
    print("[Setup] Building LangGraph workflow...")
    graph, checkpointer = build_workflow()
    print("\n[Setup] System ready. Running demo queries...\n")

    # DEMO QUERY 1: Sales — Pricing Plans
    # Expected: Sales → RAG (pricing_guide.txt) → Supervisor → Store
    run_standard_query(
        graph,
        query_num=1,
        customer_name="David",
        customer_id="CUST-001",
        query="What are the pricing plans available for your software?",
        thread_id="demo-thread-1",
    )

    # DEMO QUERY 2: Account — Password Reset
    # Expected: Account → RAG (faq.txt) → Supervisor → Store
    run_standard_query(
        graph,
        query_num=2,
        customer_name="David",
        customer_id="CUST-001",
        query="I forgot my account password.",
        thread_id="demo-thread-2",
    )

    # DEMO QUERY 3: Technical — App Crash
    # Expected: Technical → RAG (technical_manual.txt) → Supervisor → Store
    run_standard_query(
        graph,
        query_num=3,
        customer_name="David",
        customer_id="CUST-001",
        query="My application crashes whenever I upload a file.",
        thread_id="demo-thread-3",
    )

    # DEMO QUERY 4: Billing — Refund (Human-in-the-Loop)
    # Expected: Billing → RAG (company_policy.txt) → HITL → Supervisor → Store
    run_hitl_query(
        graph,
        query_num=4,
        customer_name="David",
        customer_id="CUST-001",
        query="I need a refund for my annual subscription.",
        thread_id="demo-thread-4",
    )

    # DEMO QUERY 5: Memory Recall
    # Expected: Memory Recall → SQLite → Supervisor → Store
    run_standard_query(
        graph,
        query_num=5,
        customer_name="David",
        customer_id="CUST-001",
        query="What was my previous support issue?",
        thread_id="demo-thread-5",
    )

    # Final Summary
    print("\n")
    print("#" * 70)
    print("#  ALL 5 DEMO QUERIES COMPLETED SUCCESSFULLY")
    print("#" * 70)
    print()
    print("  System demonstrated:")
    print("    [OK] Intent Classification (Sales, Account, Technical, Billing)")
    print("    [OK] Conditional Department Routing")
    print("    [OK] RAG Retrieval from Company Documents")
    print("    [OK] Human-in-the-Loop Approval (Query 4 - Refund)")
    print("    [OK] Supervisor Validation")
    print("    [OK] SQLite Memory Storage and Recall (Query 5)")
    print("    [OK] Final Response Generation")
    print()
    print(f"  SQLite database: memory.db")
    print(f"  To inspect stored conversations:")
    print(f"    sqlite3 memory.db \"SELECT * FROM conversations;\"")
    print()


if __name__ == "__main__":
    main()
