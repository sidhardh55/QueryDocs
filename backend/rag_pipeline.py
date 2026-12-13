"""Gemini LLM initialization and LCEL RAG pipeline with query rewriting and citations."""

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.vector_store import DEFAULT_TOP_K, similarity_search


DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
_PLACEHOLDER_KEYS = {"", "your_gemini_api_key_here", "your_actual_api_key"}

REWRITE_SYSTEM_PROMPT = (
    "Given the conversation history and the latest user question, rewrite the "
    "latest question into a concise, standalone search query that can be used "
    "to retrieve relevant passages from uploaded PDF documents. "
    "Do NOT answer the question. Only return the standalone search query."
)

QA_SYSTEM_PROMPT = (
    "You are a precise document question-answering assistant. "
    "Answer the user's question STRICTLY using the retrieved document context below. "
    "Do not use outside knowledge, do not extrapolate, and do not fabricate details. "
    "If the retrieved context does not contain enough information to answer the question, "
    'clearly reply: "I could not find the answer to that question in the uploaded document(s)." '
    "Keep your answer clear, accurate, and concise."
)


def _load_env() -> None:
    """Load environment variables from .env, refreshing empty values if updated."""
    if not os.getenv("GOOGLE_API_KEY", "").strip():
        load_dotenv(override=True)
    else:
        load_dotenv()


def get_gemini_model_name() -> str:
    """Return the configured Gemini model name from environment variables."""
    _load_env()
    model_name = os.getenv("GEMINI_MODEL", "").strip()
    return model_name or DEFAULT_GEMINI_MODEL


def get_google_api_key() -> str:
    """Return the configured Google Gemini API key or raise a clear error."""
    _load_env()
    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    if api_key in _PLACEHOLDER_KEYS:
        raise ValueError(
            "GOOGLE_API_KEY is not configured. "
            "Please add a valid Gemini API key to your .env file."
        )
    return api_key


def get_llm(
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
) -> ChatGoogleGenerativeAI:
    """Initialize and return a ChatGoogleGenerativeAI instance."""
    resolved_model = (model_name or "").strip() or get_gemini_model_name()
    api_key = get_google_api_key()
    kwargs: Dict[str, Any] = {
        "model": resolved_model,
        "google_api_key": api_key,
    }
    if temperature is not None:
        kwargs["temperature"] = temperature
    return ChatGoogleGenerativeAI(**kwargs)


def _extract_text(response: Any) -> str:
    """Normalize LLM message output into a clean string."""
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
        return "".join(parts).strip()
    return str(content).strip()


def _to_langchain_messages(
    chat_history: Optional[Sequence[Dict[str, str]]],
    max_turns: int = 6,
) -> List[BaseMessage]:
    """Convert chat history dicts into LangChain HumanMessage/AIMessage objects."""
    if not chat_history:
        return []

    recent = list(chat_history)[-(max_turns * 2) :]
    messages: List[BaseMessage] = []
    for msg in recent:
        role = (msg.get("role") or "").strip().lower()
        content = (msg.get("content") or "").strip()
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    return messages


def rewrite_query(
    question: str,
    chat_history: Sequence[Dict[str, str]],
    llm: BaseChatModel,
) -> str:
    """Rewrite a follow-up question into a standalone retrieval query."""
    history_messages = _to_langchain_messages(chat_history)
    if not history_messages:
        return question.strip()

    rewrite_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", REWRITE_SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{question}"),
        ]
    )
    chain = rewrite_prompt | llm | RunnableLambda(_extract_text)
    rewritten = chain.invoke(
        {"chat_history": history_messages, "question": question.strip()}
    )
    return rewritten or question.strip()


def format_context(documents: Sequence[Document]) -> str:
    """Format retrieved chunks with source filename and page number headers."""
    sections: List[str] = []
    for doc in documents:
        source = doc.metadata.get("source", "Unknown document")
        page = doc.metadata.get("page", "?")
        sections.append(f"[Source: {source}, Page {page}]\n{doc.page_content.strip()}")
    return "\n\n---\n\n".join(sections)


def extract_citations(documents: Sequence[Document]) -> List[Dict[str, Any]]:
    """Return deduplicated source citations preserving retrieval order."""
    grouped: Dict[Tuple[str, Any], List[str]] = {}
    for doc in documents:
        source = str(doc.metadata.get("source", "Unknown document"))
        page = doc.metadata.get("page", "?")
        key = (source, page)
        snippet = doc.page_content.strip()
        if key not in grouped:
            grouped[key] = []
        if snippet and snippet not in grouped[key]:
            grouped[key].append(snippet)

    return [
        {"source": source, "page": page, "snippets": snippets}
        for (source, page), snippets in grouped.items()
    ]


def answer_question(
    question: str,
    vector_store: FAISS,
    chat_history: Optional[Sequence[Dict[str, str]]] = None,
    k: int = DEFAULT_TOP_K,
    llm: Optional[BaseChatModel] = None,
    use_query_rewriting: bool = True,
) -> Dict[str, Any]:
    """Retrieve relevant chunks from FAISS and generate a grounded Gemini answer."""
    cleaned_question = (question or "").strip()
    if not cleaned_question:
        raise ValueError("Question cannot be empty.")

    active_llm = llm or get_llm()
    history_messages = _to_langchain_messages(chat_history)

    search_query = cleaned_question
    if use_query_rewriting and history_messages:
        search_query = rewrite_query(cleaned_question, chat_history or [], active_llm)

    retrieved_docs = similarity_search(vector_store, search_query, k=k)
    if not retrieved_docs:
        return {
            "answer": "I could not find the answer to that question in the uploaded document(s).",
            "sources": [],
            "rewritten_query": search_query,
        }

    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", QA_SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "Context:\n{context}\n\nQuestion:\n{question}"),
        ]
    )
    qa_chain = qa_prompt | active_llm | RunnableLambda(_extract_text)

    answer = qa_chain.invoke(
        {
            "chat_history": history_messages,
            "context": format_context(retrieved_docs),
            "question": cleaned_question,
        }
    )

    return {
        "answer": answer,
        "sources": extract_citations(retrieved_docs),
        "rewritten_query": search_query,
    }
