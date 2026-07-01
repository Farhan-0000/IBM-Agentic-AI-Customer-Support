# LangGraph Workflow Architecture

This diagram illustrates the complete workflow of the AI-Powered Customer Support Automation System.

```mermaid
graph TD
    START((START)) --> A["receive_query"]
    A --> B{"is_memory_recall?"}
    
    B -->|Yes| C["retrieve_memory"]
    B -->|No| D["classify_intent"]
    
    C --> K["supervisor_validation"]
    
    D --> D2["department_routing"]
    D2 --> E["rag_retrieve"]
    
    E -->|Sales| G1["sales_agent"]
    E -->|Technical| G2["technical_agent"]
    E -->|Billing| G3["billing_agent"]
    E -->|Account| G4["account_agent"]
    
    G1 --> L{"needs_human_approval?"}
    G2 --> L
    G3 --> L
    G4 --> L
    
    L -->|Yes| M["human_approval"]
    L -->|No| K
    
    M --> K
    
    K --> N["generate_response"]
    N --> O["store_memory"]
    O --> END_NODE((END))

    classDef startEnd fill:#28a745,stroke:#fff,stroke-width:2px,color:#fff;
    classDef process fill:#007bff,stroke:#fff,stroke-width:2px,color:#fff;
    classDef decision fill:#ffc107,stroke:#fff,stroke-width:2px,color:#000;
    classDef memory fill:#6f42c1,stroke:#fff,stroke-width:2px,color:#fff;
    classDef human fill:#dc3545,stroke:#fff,stroke-width:2px,color:#fff;
    classDef supervisor fill:#17a2b8,stroke:#fff,stroke-width:2px,color:#fff;
    classDef rag fill:#fd7e14,stroke:#fff,stroke-width:2px,color:#fff;
    classDef agent fill:#20c997,stroke:#fff,stroke-width:2px,color:#fff;

    class START,END_NODE startEnd;
    class A,D,D2,N process;
    class B,L decision;
    class C,O memory;
    class E rag;
    class G1,G2,G3,G4 agent;
    class M human;
    class K supervisor;
```
