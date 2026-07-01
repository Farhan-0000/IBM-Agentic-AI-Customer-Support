"""
SQLite storage for customer conversation history.

This is the only persistent store for conversations.
MemorySaver is used separately just for HITL checkpointing.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "memory.db")


def init_db():
    """Create the conversations table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            customer_name TEXT,
            customer_query TEXT NOT NULL,
            detected_intent TEXT,
            assigned_department TEXT,
            final_response TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print(f"[SQLite Memory] Database initialized at: {DB_PATH}")


def store_conversation(state: dict) -> None:
    """Insert a completed interaction into the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO conversations (
            customer_id, customer_name, customer_query,
            detected_intent, assigned_department, final_response
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        state.get("customer_id", ""),
        state.get("customer_name", ""),
        state.get("customer_query", ""),
        state.get("detected_intent", ""),
        state.get("assigned_department", ""),
        state.get("final_response", ""),
    ))
    conn.commit()
    conn.close()
    print(f"[SQLite Memory] Conversation stored for customer: {state.get('customer_name', 'Unknown')}")


def retrieve_conversation_history(customer_id: str) -> list:
    """Fetch all past conversations for a customer, ordered by time."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT customer_name, customer_query, detected_intent,
               assigned_department, final_response, timestamp
        FROM conversations
        WHERE customer_id = ?
        ORDER BY timestamp ASC
    """, (customer_id,))

    rows = cursor.fetchall()
    conn.close()

    history = []
    for row in rows:
        history.append({
            "customer_name": row[0],
            "customer_query": row[1],
            "detected_intent": row[2],
            "assigned_department": row[3],
            "final_response": row[4],
            "timestamp": row[5],
        })

    print(f"[SQLite Memory] Retrieved {len(history)} previous conversation(s) for customer_id: {customer_id}")
    return history
