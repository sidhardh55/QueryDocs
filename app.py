"""QueryDocs – AI-Powered Document Question Answering System."""

from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

import streamlit as st
from streamlit import config as st_config

from backend.document_loader import load_pdf
from backend.embeddings import get_embeddings
from backend.rag_pipeline import answer_question, get_gemini_model_name, get_google_api_key
from backend.text_splitter import split_documents
from backend.vector_store import create_vector_store
from ui.components import (
    render_chat_messages,
    render_sidebar_brand,
    render_sidebar_documents,
    render_sidebar_history,
    render_top_workspace_bar,
    render_welcome_screen,
)
from ui.styles import inject_styles


UPLOAD_DIR = Path(__file__).resolve().parent / "data" / "uploaded_documents"


@st.cache_resource(show_spinner="Loading local embedding model...")
def load_embedding_model():
    """Cache the HuggingFace embedding model across Streamlit reruns."""
    return get_embeddings()


def get_max_upload_mb() -> int:
    """Read the actual configured Streamlit max upload size in MB."""
    limit = st_config.get_option("server.maxUploadSize")
    return int(limit) if limit else 200


def init_session_state() -> None:
    """Initialize required Streamlit session state keys."""
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversations" not in st.session_state:
        st.session_state.conversations = []
    if "active_chat_id" not in st.session_state:
        st.session_state.active_chat_id = uuid4().hex[:8]
    if "processed_files" not in st.session_state:
        st.session_state.processed_files = []
    if "total_chunks" not in st.session_state:
        st.session_state.total_chunks = 0
    if "processing_status" not in st.session_state:
        st.session_state.processing_status = "Awaiting Upload"
    if "uploader_key" not in st.session_state:
        st.session_state.uploader_key = 0
    if "top_k" not in st.session_state:
        st.session_state.top_k = 4
    if "use_rewriting" not in st.session_state:
        st.session_state.use_rewriting = True
    if "last_error" not in st.session_state:
        st.session_state.last_error = ""


def clear_uploaded_pdfs() -> None:
    """Remove uploaded PDFs from disk while preserving .gitkeep."""
    if not UPLOAD_DIR.exists():
        return
    for item in UPLOAD_DIR.iterdir():
        if item.is_file() and item.suffix.lower() == ".pdf":
            item.unlink(missing_ok=True)


def reset_session() -> None:
    """Clear indexed documents, chat history, and uploaded PDFs."""
    st.session_state.vector_store = None
    st.session_state.messages = []
    st.session_state.conversations = []
    st.session_state.active_chat_id = uuid4().hex[:8]
    st.session_state.processed_files = []
    st.session_state.total_chunks = 0
    st.session_state.processing_status = "Awaiting Upload"
    st.session_state.last_error = ""
    st.session_state.uploader_key += 1
    clear_uploaded_pdfs()


def save_uploaded_file(uploaded_file: Any) -> Path:
    """Persist an uploaded Streamlit file to data/uploaded_documents/."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    clean_name = Path(uploaded_file.name).name
    target_path = UPLOAD_DIR / clean_name
    target_path.write_bytes(uploaded_file.getbuffer())
    return target_path


def sync_active_conversation() -> None:
    """Save or update the active chat thread in session conversation history."""
    messages = st.session_state.messages
    if not messages:
        return

    chat_id = st.session_state.active_chat_id
    first_user = next(
        (m["content"].strip() for m in messages if m.get("role") == "user" and m.get("content")),
        "New conversation",
    )
    title = first_user if len(first_user) <= 34 else f"{first_user[:34]}..."

    for conv in st.session_state.conversations:
        if conv["id"] == chat_id:
            conv["title"] = title
            conv["messages"] = list(messages)
            return

    st.session_state.conversations.append(
        {
            "id": chat_id,
            "title": title,
            "messages": list(messages),
        }
    )


def start_new_chat() -> None:
    """Archive current non-empty chat and start a fresh conversation thread."""
    sync_active_conversation()
    st.session_state.messages = []
    st.session_state.active_chat_id = uuid4().hex[:8]


def switch_conversation(chat_id: str) -> None:
    """Switch the active chat view to a saved session conversation."""
    sync_active_conversation()
    for conv in st.session_state.conversations:
        if conv["id"] == chat_id:
            st.session_state.active_chat_id = chat_id
            st.session_state.messages = list(conv.get("messages", []))
            return


def process_uploaded_pdfs(uploaded_files: List[Any]) -> None:
    """Save, extract, chunk, and index uploaded PDF files into FAISS."""
    if not uploaded_files:
        st.warning("Select at least one PDF file before processing.")
        return

    all_pages = []
    file_records: List[Dict[str, Any]] = []
    errors: List[str] = []
    st.session_state.last_error = ""

    progress_bar = st.progress(0, text="Preparing uploaded PDFs...")
    total_files = len(uploaded_files)

    try:
        for idx, uploaded_file in enumerate(uploaded_files):
            clean_name = Path(uploaded_file.name).name
            progress_bar.progress(
                int(((idx + 0.3) / (total_files + 1)) * 100),
                text=f"Extracting text from {clean_name}...",
            )
            saved_path = save_uploaded_file(uploaded_file)
            size_bytes = saved_path.stat().st_size if saved_path.exists() else 0

            try:
                pages = load_pdf(saved_path)
            except Exception as exc:
                errors.append(f"{saved_path.name}: {exc}")
                saved_path.unlink(missing_ok=True)
                continue

            all_pages.extend(pages)
            file_records.append(
                {
                    "name": saved_path.name,
                    "pages": len(pages),
                    "size_bytes": size_bytes,
                    "chunks": 0,
                    "status": "Ready",
                }
            )

        for err in errors:
            st.error(err)

        if not all_pages:
            st.session_state.processing_status = "Error"
            st.session_state.last_error = "; ".join(errors) if errors else "No extractable text found."
            progress_bar.empty()
            return

        progress_bar.progress(72, text="Chunking extracted document pages...")
        chunks = split_documents(all_pages)
        chunk_counts = Counter(chunk.metadata.get("source", "") for chunk in chunks)
        for rec in file_records:
            rec["chunks"] = int(chunk_counts.get(rec["name"], 0))

        progress_bar.progress(88, text="Generating embeddings & building FAISS index...")
        embeddings = load_embedding_model()
        st.session_state.vector_store = create_vector_store(chunks, embeddings)
        st.session_state.processed_files = file_records
        st.session_state.total_chunks = len(chunks)
        st.session_state.processing_status = "Indexed & Ready"

        progress_bar.progress(100, text="Index ready.")
        st.success(
            f"Indexed {len(all_pages)} page(s) into {len(chunks)} chunk(s) "
            f"across {len(file_records)} PDF(s)."
        )
    except Exception as exc:
        st.session_state.processing_status = "Error"
        st.session_state.last_error = str(exc)
        st.error(f"Document processing failed: {exc}")
    finally:
        progress_bar.empty()


def check_api_key_configured() -> bool:
    """Check whether GOOGLE_API_KEY is configured without exposing its value."""
    try:
        get_google_api_key()
        return True
    except ValueError:
        return False


def run_qa_turn(question: str) -> None:
    """Execute a RAG Q&A turn and update session messages."""
    prior_history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]
    st.session_state.messages.append({"role": "user", "content": question})

    try:
        with st.spinner("Searching documents and synthesizing answer..."):
            result = answer_question(
                question=question,
                vector_store=st.session_state.vector_store,
                chat_history=prior_history,
                k=st.session_state.top_k,
                use_query_rewriting=st.session_state.use_rewriting,
            )
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result.get("sources", []),
            }
        )
    except ValueError as exc:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Configuration error: {exc}",
                "sources": [],
                "is_error": True,
            }
        )
    except Exception as exc:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Failed to generate answer: {exc}",
                "sources": [],
                "is_error": True,
            }
        )

    sync_active_conversation()


def regenerate_answer(assistant_idx: int) -> None:
    """Regenerate the assistant response at assistant_idx using existing backend."""
    if assistant_idx <= 0 or assistant_idx >= len(st.session_state.messages):
        return
    user_msg = st.session_state.messages[assistant_idx - 1]
    if user_msg.get("role") != "user":
        return

    prior_history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[: assistant_idx - 1]
    ]
    question = user_msg["content"]

    try:
        with st.spinner("Regenerating answer..."):
            result = answer_question(
                question=question,
                vector_store=st.session_state.vector_store,
                chat_history=prior_history,
                k=st.session_state.top_k,
                use_query_rewriting=st.session_state.use_rewriting,
            )
        st.session_state.messages[assistant_idx] = {
            "role": "assistant",
            "content": result["answer"],
            "sources": result.get("sources", []),
        }
    except Exception as exc:
        st.session_state.messages[assistant_idx] = {
            "role": "assistant",
            "content": f"Failed to regenerate answer: {exc}",
            "sources": [],
            "is_error": True,
        }

    sync_active_conversation()


def render_sidebar(api_ready: bool, max_upload_mb: int) -> None:
    """Render the Left Sidebar with branding, uploads, documents, history, and settings."""
    with st.sidebar:
        render_sidebar_brand()

        if st.button("＋  New Chat", key="qd_new_chat", type="primary", use_container_width=True):
            start_new_chat()
            st.rerun()

        st.markdown('<div class="qd-section-label">Upload Documents</div>', unsafe_allow_html=True)
        sidebar_files = st.file_uploader(
            "Upload PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=f"pdf_uploader_{st.session_state.uploader_key}",
        )
        st.markdown(
            f'<div class="qd-upload-meta">Supported: PDF · Max {max_upload_mb} MB per file</div>',
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            process_clicked = st.button(
                "Process PDFs",
                key="qd_process_sidebar",
                use_container_width=True,
            )
        with col2:
            reset_clicked = st.button(
                "Reset Session",
                key="qd_reset_session",
                use_container_width=True,
            )

        if reset_clicked:
            reset_session()
            st.rerun()

        if process_clicked:
            process_uploaded_pdfs(sidebar_files or [])

        st.markdown('<div class="qd-section-label">Uploaded Documents</div>', unsafe_allow_html=True)
        render_sidebar_documents(st.session_state.processed_files)

        st.markdown('<div class="qd-section-label">Recent Conversations</div>', unsafe_allow_html=True)
        selected_chat_id = render_sidebar_history(
            st.session_state.conversations,
            st.session_state.active_chat_id,
        )
        if selected_chat_id and selected_chat_id != st.session_state.active_chat_id:
            switch_conversation(selected_chat_id)
            st.rerun()

        st.divider()
        with st.expander("Settings", expanded=False):
            if api_ready:
                st.caption(f"Gemini Model: `{get_gemini_model_name()}`")
            else:
                st.warning("Missing `GOOGLE_API_KEY` in `.env`.")

            st.session_state.top_k = st.slider(
                "Retrieved chunks (k)",
                min_value=1,
                max_value=8,
                value=st.session_state.top_k,
            )
            st.session_state.use_rewriting = st.toggle(
                "Rewrite follow-up questions",
                value=st.session_state.use_rewriting,
            )


def main() -> None:
    """Run the QueryDocs Streamlit application."""
    st.set_page_config(
        page_title="QueryDocs — Every document has answers",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    init_session_state()

    api_ready = check_api_key_configured()
    max_upload_mb = get_max_upload_mb()

    render_sidebar(api_ready=api_ready, max_upload_mb=max_upload_mb)

    render_top_workspace_bar(
        model_name=get_gemini_model_name(),
        api_ready=api_ready,
        processed_files=st.session_state.processed_files,
        total_chunks=st.session_state.total_chunks,
    )

    clicked_suggestion: Optional[str] = None
    regen_idx: Optional[int] = None

    if not st.session_state.messages:
        clicked_suggestion = render_welcome_screen(
            has_documents=st.session_state.vector_store is not None
        )
    else:
        regen_idx = render_chat_messages(st.session_state.messages)

    user_prompt = st.chat_input("Ask QueryDocs anything about your uploaded documents...")
    pending_question = user_prompt or clicked_suggestion

    if pending_question:
        if st.session_state.vector_store is None:
            st.warning("Please upload and process at least one PDF document before asking questions.")
            return
        run_qa_turn(pending_question)
        st.rerun()

    if regen_idx is not None and st.session_state.vector_store is not None:
        regenerate_answer(regen_idx)
        st.rerun()


if __name__ == "__main__":
    main()
