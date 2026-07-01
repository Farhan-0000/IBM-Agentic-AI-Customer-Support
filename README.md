# AI-Powered Customer Support Automation System

## ABC Technologies

An intelligent customer support automation system built using **Python** and the **LangGraph** framework. The system automates customer support operations for ABC Technologies, a SaaS company providing cloud-based business management software.

---

## Project Description

This system automates the entire customer support workflow by:

1. **Receiving** customer queries and identifying whether they are memory recall requests.
2. **Classifying** the customer's intent into one of four departments: Sales, Technical Support, Billing, or Account.
3. **Retrieving** relevant information from company documents using a RAG (Retrieval-Augmented Generation) pipeline powered by FAISS.
4. **Routing** the request to a specialized support agent (Sales, Technical, Billing, or Account) that generates a context-grounded response.
5. **Detecting** high-risk requests (refunds, cancellations, account closures, compensation, escalation) and pausing for **Human-in-the-Loop** supervisor approval.
6. **Validating** every response through a Supervisor Agent for correctness, completeness, and clarity.
7. **Storing** all interactions in a **SQLite** database for conversation memory and future recall.

---

## Prerequisites

- **Python 3.10+** installed
- **Ollama** installed and running locally ([https://ollama.com](https://ollama.com))
- The following Ollama models pulled:
  ```bash
  ollama pull gemma3:4b
  ollama pull nomic-embed-text
  ```

---

## Installation Steps

### 1. Clone or download the project

```bash
cd "s:\Internship\Customer Support Automation"
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate      # On Windows
# source venv/bin/activate # On macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file and adjust if needed:

```bash
copy .env.example .env
```

Default configuration (works out of the box if Ollama is running locally):
```
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_LLM_MODEL=gemma3:4b
OLLAMA_EMBED_MODEL=nomic-embed-text
```

### 5. Ensure Ollama is running

```bash
ollama serve
```

---

## Execution Instructions

Run the complete demonstration:

```bash
python main.py
```

This will execute all five sample queries sequentially, displaying:
- Detected Intent
- Department Routing
- RAG Retrieval (source documents and retrieved content)
- Human Approval Status (where applicable)
- Supervisor Validation feedback
- SQLite Memory Storage/Retrieval status
- Final Customer Response

---

## Project Structure

```
Customer Support Automation/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variable template
├── main.py                            # Application entry point (runs 5 demo queries)
│
├── workflow/                          # LangGraph workflow definition
│   ├── __init__.py
│   ├── graph.py                       # Workflow graph assembly and compilation
│   └── state.py                       # State TypedDict definition
│
├── nodes/                             # All workflow processing nodes
│   ├── __init__.py
│   ├── receive_query.py               # Entry node — receives customer query
│   ├── intent_classifier.py           # Intent classification and memory recall check
│   ├── routing.py                     # Conditional routing logic
│   ├── rag_retriever.py               # RAG document retrieval node
│   ├── human_approval.py              # Human-in-the-loop approval node
│   ├── supervisor.py                  # Supervisor validation agent
│   ├── response_generator.py          # Final response generation node
│   ├── memory_manager.py              # SQLite memory store/retrieve nodes
│   └── agents/                        # Specialized department agents
│       ├── __init__.py
│       ├── sales_agent.py             # Sales Support agent
│       ├── technical_agent.py         # Technical Support agent
│       ├── billing_agent.py           # Billing Support agent
│       └── account_agent.py           # Account Support agent
│
├── rag/                               # RAG pipeline modules
│   ├── __init__.py
│   ├── document_loader.py            # Document loading and chunking
│   └── vector_store.py               # FAISS vector store management
│
├── memory/                            # Conversation memory module
│   ├── __init__.py
│   └── sqlite_memory.py              # SQLite database operations
│
├── documents/                         # Company knowledge base documents
│   ├── company_policy.txt             # Company Policy Document
│   ├── pricing_guide.txt              # Pricing Guide
│   ├── technical_manual.txt           # Technical Manual
│   └── faq.txt                        # FAQ Document
│
├── docs/                              # Documentation and diagrams
│   ├── workflow_diagram.png           # LangGraph workflow architecture diagram
│   └── documentation_report.md        # Complete workflow documentation report
│
├── screenshots/                       # Execution screenshots
│
└── memory.db                          # SQLite database (created at runtime)
```

---

## Demonstration Guide

### Query 1: Sales — Pricing Plans
**Input:** "What are the pricing plans available for your software?"
**Expected Flow:** Receive -> Classify (Sales) -> Department Routing -> RAG (pricing_guide.txt) -> Sales Agent -> Supervisor -> Store -> Response

### Query 2: Account — Password Reset
**Input:** "I forgot my account password."
**Expected Flow:** Receive -> Classify (Account) -> Department Routing -> RAG (faq.txt) -> Account Agent -> Supervisor -> Store -> Response

### Query 3: Technical — Application Crash
**Input:** "My application crashes whenever I upload a file."
**Expected Flow:** Receive -> Classify (Technical) -> Department Routing -> RAG (technical_manual.txt) -> Technical Agent -> Supervisor -> Store -> Response

### Query 4: Billing — Refund (Human-in-the-Loop)
**Input:** "I need a refund for my annual subscription."
**Expected Flow:** Receive -> Classify (Billing) -> Department Routing -> RAG (company_policy.txt) -> Billing Agent -> **Human Approval** -> Supervisor -> Store -> Response

### Query 5: Memory Recall
**Input:** "What was my previous support issue?"
**Expected Flow:** Receive → Memory Recall → SQLite Retrieval → Supervisor → Store → Response

---

## Key Design Decisions

### Memory Architecture
- **SQLite Database (`memory.db`)**: The *only* persistent storage for customer conversation history and memory recall.
- **LangGraph MemorySaver**: Used *exclusively* as a checkpointer for the Human-in-the-Loop pause/resume functionality. It is not used for business logic memory.

### RAG Pipeline
- Uses **FAISS** for in-memory vector similarity search.
- Uses **nomic-embed-text** via Ollama for local embedding generation.
- Documents are chunked using LangChain's `RecursiveCharacterTextSplitter`.

### LLM
- Uses **gemma3:4b** via Ollama for all LLM tasks (classification, agent responses, supervisor validation).
- All processing runs locally — no external API calls required.

---

## Database Inspection

After running the demo, inspect stored conversations:

```bash
sqlite3 memory.db "SELECT id, customer_name, customer_query, assigned_department, timestamp FROM conversations;"
```
