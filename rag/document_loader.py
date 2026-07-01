"""Document loader - reads company docs from disk and splits them into chunks."""

import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

DOCUMENTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "documents")

# Map filenames to readable source names for metadata
DOCUMENT_FILES = {
    "company_policy.txt": "Company Policy Document",
    "pricing_guide.txt": "Pricing Guide",
    "technical_manual.txt": "Technical Manual",
    "faq.txt": "FAQ Document",
}


def load_and_split_documents(chunk_size: int = 500, chunk_overlap: int = 50) -> list:
    """Load all company docs, split into chunks, return as Document objects."""
    all_documents = []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )

    for filename, source_name in DOCUMENT_FILES.items():
        filepath = os.path.join(DOCUMENTS_DIR, filename)

        if not os.path.exists(filepath):
            print(f"[RAG Document Loader] WARNING: {filepath} not found, skipping.")
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()

        chunks = text_splitter.split_text(raw_text)

        for chunk in chunks:
            doc = Document(
                page_content=chunk,
                metadata={"source": source_name, "filename": filename}
            )
            all_documents.append(doc)

    print(f"[RAG Document Loader] Loaded {len(all_documents)} chunks from {len(DOCUMENT_FILES)} documents.")
    return all_documents
