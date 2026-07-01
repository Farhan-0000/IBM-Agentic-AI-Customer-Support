"""
LangGraph workflow definition.

Builds the full support workflow graph:
  receive_query -> memory check -> classify intent -> department routing ->
  RAG retrieval -> agent -> (optional HITL) -> supervisor -> response -> store

MemorySaver is only used for HITL checkpointing, not conversation memory.
"""

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from workflow.state import CustomerSupportState

from nodes.receive_query import receive_query
from nodes.intent_classifier import check_memory_recall, classify_intent
from nodes.routing import route_memory_or_classify, route_to_department_agent, route_human_approval, department_routing
from nodes.rag_retriever import rag_retrieve
from nodes.agents.sales_agent import sales_agent
from nodes.agents.technical_agent import technical_agent
from nodes.agents.billing_agent import billing_agent
from nodes.agents.account_agent import account_agent
from nodes.human_approval import human_approval
from nodes.supervisor import supervisor_validation
from nodes.response_generator import generate_response
from nodes.memory_manager import retrieve_memory, store_memory


def build_workflow():
    """Build and compile the LangGraph workflow. Returns (graph, checkpointer)."""

    workflow = StateGraph(CustomerSupportState)

    # Register nodes
    workflow.add_node("receive_query", receive_query)
    workflow.add_node("check_memory_recall", check_memory_recall)
    workflow.add_node("retrieve_memory", retrieve_memory)
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("department_routing", department_routing)
    workflow.add_node("rag_retrieve", rag_retrieve)
    workflow.add_node("sales_agent", sales_agent)
    workflow.add_node("technical_agent", technical_agent)
    workflow.add_node("billing_agent", billing_agent)
    workflow.add_node("account_agent", account_agent)
    workflow.add_node("human_approval", human_approval)
    workflow.add_node("supervisor_validation", supervisor_validation)
    workflow.add_node("generate_response", generate_response)
    workflow.add_node("store_memory", store_memory)

    # Entry point
    workflow.add_edge(START, "receive_query")
    workflow.add_edge("receive_query", "check_memory_recall")

    # Branch: memory recall or standard classification
    workflow.add_conditional_edges(
        "check_memory_recall",
        route_memory_or_classify,
        {
            "retrieve_memory": "retrieve_memory",
            "classify_intent": "classify_intent",
        }
    )

    # Memory recall goes straight to supervisor
    workflow.add_edge("retrieve_memory", "supervisor_validation")

    # Standard path: classify -> route department -> RAG -> agent
    workflow.add_edge("classify_intent", "department_routing")
    workflow.add_edge("department_routing", "rag_retrieve")

    # Route to the right agent based on intent
    workflow.add_conditional_edges(
        "rag_retrieve",
        route_to_department_agent,
        {
            "sales_agent": "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent": "billing_agent",
            "account_agent": "account_agent",
        }
    )

    # Each agent either needs human approval or goes to supervisor
    for agent_name in ["sales_agent", "technical_agent", "billing_agent", "account_agent"]:
        workflow.add_conditional_edges(
            agent_name,
            route_human_approval,
            {"human_approval": "human_approval", "supervisor_validation": "supervisor_validation"}
        )

    # After approval, continue to supervisor
    workflow.add_edge("human_approval", "supervisor_validation")

    # Final chain: supervisor -> response -> store -> done
    workflow.add_edge("supervisor_validation", "generate_response")
    workflow.add_edge("generate_response", "store_memory")
    workflow.add_edge("store_memory", END)

    # MemorySaver only used for HITL interrupt/resume, not conversation history
    checkpointer = MemorySaver()
    compiled_graph = workflow.compile(checkpointer=checkpointer)

    print("[Workflow] LangGraph workflow compiled successfully.")
    return compiled_graph, checkpointer
