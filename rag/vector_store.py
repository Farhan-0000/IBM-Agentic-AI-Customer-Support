"""FAISS vector store - embeds documents and runs similarity searches."""

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from rag.document_loader import load_and_split_documents

_vector_store = None


def initialize_vector_store(ollama_base_url: str = "http://localhost:11434",
                            embed_model: str = "nomic-embed-text") -> FAISS:
    """Load docs, generate embeddings, and build the FAISS index."""
    global _vector_store

    print(f"[RAG Vector Store] Initializing FAISS with embedding model: {embed_model}")

    documents = load_and_split_documents()

    embeddings = OllamaEmbeddings(
        model=embed_model,
        base_url=ollama_base_url,
    )

    _vector_store = FAISS.from_documents(documents, embeddings)

    print(f"[RAG Vector Store] FAISS index built with {len(documents)} document chunks.")
    return _vector_store


def get_vector_store() -> FAISS:
    """Get the initialized vector store, or raise if not ready."""
    if _vector_store is None:
        raise RuntimeError(
            "Vector store not initialized. Call initialize_vector_store() first."
        )
    return _vector_store


def similarity_search(query: str, k: int = 3) -> list:
    """Find the top-k most relevant document chunks for the given query."""
    store = get_vector_store()
    results = store.similarity_search(query, k=k)

    sources = set(doc.metadata.get("source", "Unknown") for doc in results)
    print(f"[RAG Vector Store] Retrieved {len(results)} chunks from: {', '.join(sources)}")

    return results
