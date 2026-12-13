"""FAISS vector store creation, persistence, and similarity search."""

from pathlib import Path
from typing import List, Sequence, Union

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import VectorStoreRetriever


DEFAULT_TOP_K = 4


def create_vector_store(
    chunks: Sequence[Document],
    embeddings: Embeddings,
) -> FAISS:
    """Build an in-memory FAISS index from document chunks."""
    chunk_list = list(chunks)
    if not chunk_list:
        raise ValueError("Cannot create a vector store from an empty chunk list.")
    return FAISS.from_documents(chunk_list, embeddings)


def add_documents_to_vector_store(
    vector_store: FAISS,
    chunks: Sequence[Document],
) -> FAISS:
    """Add new document chunks to an existing FAISS index."""
    chunk_list = list(chunks)
    if not chunk_list:
        raise ValueError("Cannot add an empty chunk list to the vector store.")
    vector_store.add_documents(chunk_list)
    return vector_store


def save_vector_store(
    vector_store: FAISS,
    index_dir: Union[str, Path],
) -> Path:
    """Persist a FAISS index to disk."""
    target = Path(index_dir)
    target.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(target))
    return target


def load_vector_store(
    index_dir: Union[str, Path],
    embeddings: Embeddings,
) -> FAISS:
    """Load a persisted FAISS index from disk."""
    target = Path(index_dir)
    if not target.exists():
        raise FileNotFoundError(f"FAISS index directory not found: {target}")
    return FAISS.load_local(
        str(target),
        embeddings,
        allow_dangerous_deserialization=True,
    )


def similarity_search(
    vector_store: FAISS,
    query: str,
    k: int = DEFAULT_TOP_K,
) -> List[Document]:
    """Run semantic similarity search against the FAISS index."""
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        raise ValueError("Search query cannot be empty.")
    if k <= 0:
        raise ValueError("k must be a positive integer.")
    return vector_store.similarity_search(cleaned_query, k=k)


def get_retriever(
    vector_store: FAISS,
    k: int = DEFAULT_TOP_K,
) -> VectorStoreRetriever:
    """Return a LangChain retriever configured with top-k similarity search."""
    if k <= 0:
        raise ValueError("k must be a positive integer.")
    return vector_store.as_retriever(search_kwargs={"k": k})
