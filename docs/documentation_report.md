# AI-Powered Customer Support Automation System — Documentation Report

## ABC Technologies

---

## 1. System Overview

The AI-Powered Customer Support Automation System is a LangGraph-based workflow application designed to automate customer support operations for ABC Technologies, a SaaS company providing cloud-based business management software.

The system replaces manual support request handling with an intelligent pipeline that classifies customer intent, routes requests to specialized agents, retrieves relevant information from company documents, and generates accurate responses — all with built-in safeguards through human approval and supervisor validation.

---

## 2. Architecture

### 2.1 Technology Stack

| Component | Technology |
|-----------|------------|
| Workflow Engine | LangGraph (StateGraph) |
| LLM | Ollama — gemma3:4b |
| Embeddings | Ollama — nomic-embed-text |
| Vector Store | FAISS (in-memory) |
| Conversation Memory | SQLite (memory.db) |
| Language | Python 3.10+ |
| Framework | LangChain + LangGraph |

### 2.2 Workflow Diagram

The complete workflow follows this sequence:

```
START
  │
  ▼
receive_query ─── Accept customer query and initialize state
  │
  ▼
check_memory_recall ─── Is this a memory recall request?
  │
  ├── YES → retrieve_memory ─── Fetch from SQLite ──────────────────┐
  │                                                                   │
  └── NO → classify_intent ─── Classify into department              │
              │                                                       │
              ▼                                                       │
         department_routing ── Explicit routing confirmation          │
              │                                                       │
              ▼                                                       │
         rag_retrieve ─── Retrieve relevant documents from FAISS      │
              │                                                       │
              ├── Sales → sales_agent                                 │
              ├── Technical → technical_agent                         │
              ├── Billing → billing_agent                             │
              └── Account → account_agent                             │
                    │                                                 │
                    ▼                                                 │
           needs_human_approval? ── Is this high-risk?                │
                    │                                                 │
                    ├── YES → human_approval ─── Pause for review     │
                    │              │                                   │
                    │              ▼                                   │
                    └── NO ──→ supervisor_validation ◄────────────────┘
                                   │
                                   ▼
                          generate_response ─── Finalize response
                                   │
                                   ▼
                            store_memory ─── Save to SQLite
                                   │
                                   ▼
                                  END
```

---

## 3. Workflow Nodes — Detailed Description

### 3.1 receive_query
**Purpose:** Entry point of the workflow. Accepts the customer query and customer information (name, ID). Initializes all state fields to default values.

**Input:** customer_name, customer_id, customer_query
**Output:** Fully initialized state dictionary

### 3.2 check_memory_recall
**Purpose:** Examines the customer query for memory-related keywords (e.g., "previous issue", "last time", "what was my"). Determines whether to bypass intent classification and route directly to memory retrieval.

**Input:** customer_query
**Output:** is_memory_recall (boolean)

### 3.3 classify_intent
**Purpose:** Uses the Ollama LLM to classify the query into one of four departments:
- **Sales** — product information, subscription plans, pricing
- **Technical** — application errors, installation, login, configuration
- **Billing** — invoices, payments, refunds
- **Account** — password reset, profile updates, activation/deactivation

**Input:** customer_query
**Output:** detected_intent, assigned_department

### 3.4 department_routing
**Purpose:** An explicit workflow node that confirms the assigned department before proceeding to the RAG retrieval phase. This satisfies the explicit Department Routing step requirement.

**Input:** assigned_department
**Output:** None (pass-through)

### 3.5 rag_retrieve
**Purpose:** Performs similarity search against the FAISS vector store to retrieve the most relevant document chunks for the customer's query.

**Input:** customer_query
**Output:** retrieved_context (concatenated relevant document chunks)

**Documents indexed:**
- Company Policy Document (company_policy.txt)
- Pricing Guide (pricing_guide.txt)
- Technical Manual (technical_manual.txt)
- FAQ Document (faq.txt)

### 3.6 Specialized Support Agents
Four agents, each receiving the pre-populated retrieved_context:

| Agent | Handles |
|-------|---------|
| **sales_agent** | Product info, pricing, subscriptions |
| **technical_agent** | Errors, installation, login, configuration |
| **billing_agent** | Invoices, payments, refunds |
| **account_agent** | Password reset, profiles, activation |

Each agent also checks for high-risk keywords to set the needs_human_approval flag.

**Input:** customer_query, retrieved_context
**Output:** draft_response, needs_human_approval, human_approval_status

### 3.7 human_approval
**Purpose:** Pauses the workflow for high-risk requests using LangGraph's `interrupt()` function. Presents the draft response to a human supervisor and waits for their decision.

**High-risk triggers:** refund, cancellation, account closure, compensation, escalation to management

**Input:** draft_response, customer_query
**Output:** human_approval_status ("approved" or "rejected")

### 3.8 supervisor_validation
**Purpose:** Reviews every response for correctness, completeness, clarity, and proper use of retrieved context. Improves the response if necessary.

**Input:** draft_response, retrieved_context, customer_query
**Output:** supervisor_feedback, improved draft_response

### 3.9 generate_response
**Purpose:** Sets the supervisor-validated draft as the final customer response.

**Input:** draft_response (validated)
**Output:** final_response

### 3.10 store_memory
**Purpose:** Saves the complete interaction to the SQLite database for future recall.

**Input:** Full state
**Output:** Side-effect (database write)

### 3.11 retrieve_memory
**Purpose:** For memory recall queries, fetches previous conversations from SQLite and generates a summary response using the LLM.

**Input:** customer_id
**Output:** conversation_history, draft_response

---

## 4. State Management

The workflow uses a `TypedDict` called `CustomerSupportState` with the following fields:

| Field | Type | Purpose |
|-------|------|---------|
| customer_name | str | Customer's display name |
| customer_id | str | Unique identifier for memory lookups |
| customer_query | str | Original query text |
| is_memory_recall | bool | Whether this is a memory recall request |
| conversation_history | list | Retrieved previous conversations |
| detected_intent | str | Classified intent |
| assigned_department | str | Routed department |
| retrieved_context | str | RAG-retrieved document content |
| draft_response | str | Agent-generated draft |
| needs_human_approval | bool | Whether approval is required |
| human_approval_status | str | "pending", "approved", "rejected", or "not_required" |
| supervisor_feedback | str | Supervisor's review notes |
| final_response | str | Final validated response |

---

## 5. RAG Pipeline

### 5.1 Document Loading
Documents are loaded from the `documents/` directory using Python's file I/O. Each document is split into chunks of 500 characters with 50-character overlap using LangChain's `RecursiveCharacterTextSplitter`.

### 5.2 Embedding
Chunks are embedded using the `nomic-embed-text` model via Ollama. This produces dense vector representations for similarity comparison.

### 5.3 Indexing
Embeddings are stored in a FAISS in-memory index. FAISS provides fast approximate nearest-neighbor search.

### 5.4 Retrieval
When a query arrives, it is embedded and compared against the index. The top 3 most similar chunks are returned and concatenated as the retrieved_context.

---

## 6. SQLite Memory Design

### 6.1 Schema
```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT NOT NULL,
    customer_name TEXT,
    customer_query TEXT NOT NULL,
    detected_intent TEXT,
    assigned_department TEXT,
    final_response TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 6.2 Important Distinction
- **SQLite** is the ONLY persistent storage for conversation history.
- **LangGraph MemorySaver** is used exclusively for checkpointing the graph state to support the Human-in-the-Loop interrupt/resume pattern.

---

## 7. Human-in-the-Loop Flow

1. The specialized agent detects high-risk keywords in the query.
2. The `needs_human_approval` flag is set to `True`.
3. The workflow routes to the `human_approval` node.
4. `interrupt()` pauses execution and returns review details to the caller.
5. The graph state is checkpointed by MemorySaver.
6. The human supervisor reviews the request and provides a decision.
7. `Command(resume="approve")` resumes the workflow.
8. The workflow continues to supervisor validation and final response generation.

---

## 8. Supervisor Validation

The supervisor agent reviews every response against four criteria:

1. **Correctness** — Does the response accurately address the query?
2. **Completeness** — Does it include all relevant information from context?
3. **Clarity** — Is it professionally written and easy to understand?
4. **Context Usage** — Has the retrieved document context been properly used?

The supervisor may rewrite or polish the response before it becomes the final output.
