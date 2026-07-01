"""RAG retrieval node - fetches relevant document chunks from the FAISS index."""

from rag.vector_store import similarity_search


def rag_retrieve(state: dict) -> dict:
    """Search FAISS for relevant docs and add them to the state."""
    print("\n" + "-" * 70)
    print("NODE: rag_retrieve")
    print("-" * 70)

    query = state.get("customer_query", "")
    print(f"  Query: {query}")

    results = similarity_search(query, k=3)

    if results:
        context_parts = []
        sources = set()
        for doc in results:
            context_parts.append(doc.page_content)
            sources.add(doc.metadata.get("source", "Unknown"))

        retrieved_context = "\n\n".join(context_parts)
        source_list = ", ".join(sources)

        print(f"  Retrieved {len(results)} relevant chunks")
        print(f"  Sources: {source_list}")
        print(f"  Context Preview: {retrieved_context[:200]}...")
    else:
        retrieved_context = "No relevant documents found."
        print("  No relevant documents found.")

    return {"retrieved_context": retrieved_context}
