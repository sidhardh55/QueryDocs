"""Local HuggingFace embedding model loader."""

import os
from typing import Optional

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings


DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def get_embedding_model_name() -> str:
    """Return the configured embedding model name from environment variables."""
    load_dotenv()
    model_name = os.getenv("EMBEDDING_MODEL", "").strip()
    return model_name or DEFAULT_EMBEDDING_MODEL


def get_embeddings(model_name: Optional[str] = None) -> HuggingFaceEmbeddings:
    """Initialize and return a local HuggingFaceEmbeddings instance."""
    resolved_model = (model_name or "").strip() or get_embedding_model_name()
    return HuggingFaceEmbeddings(
        model_name=resolved_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
