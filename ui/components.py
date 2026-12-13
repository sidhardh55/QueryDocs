"""Reusable Streamlit UI components for QueryDocs."""

import html
import json
from typing import Any, Dict, List, Optional, Sequence

import streamlit as st

from ui.styles import (
    BOOK_ICON_SVG,
    LOGO_SVG,
    PDF_ICON_SVG,
    SPARK_ICON_SVG,
    USER_ICON_SVG,
)


SUGGESTED_QUESTIONS: List[str] = [
    "Summarize this document.",
    "What are the key findings?",
    "Explain the main concepts.",
    "Find important information.",
]


def render_sidebar_brand() -> None:
    """Render the QueryDocs logo, name, and tagline in the sidebar."""
    st.markdown(
        f"""
        <div class="qd-brand">
            <div>{LOGO_SVG}</div>
            <div>
                <div class="qd-brand-title">QueryDocs</div>
                <div class="qd-brand-sub">Every document has answers.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_documents(processed_files: Sequence[Dict[str, Any]]) -> None:
    """Render uploaded/indexed document items with PDF icons and status indicators."""
    if not processed_files:
        st.caption("No PDFs indexed in this session yet.")
        return

    for doc in processed_files:
        name = html.escape(str(doc.get("name", "document.pdf")))
        pages = doc.get("pages", 0)
        chunks = doc.get("chunks", 0)
        status = doc.get("status", "Ready")
        dot_cls = "qd-dot-green" if status == "Ready" else "qd-dot-amber"
        st.markdown(
            f"""
            <div class="qd-doc-item" title="{name}">
                <div class="qd-doc-left">
                    <span>{PDF_ICON_SVG}</span>
                    <div style="min-width:0;">
                        <div class="qd-doc-name">{name}</div>
                        <div class="qd-doc-meta">{pages} pg · {chunks} chunks</div>
                    </div>
                </div>
                <span class="qd-dot {dot_cls}" title="{html.escape(str(status))}"></span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sidebar_history(
    conversations: Sequence[Dict[str, Any]],
    active_chat_id: str,
) -> Optional[str]:
    """Render recent session conversation history and return selected chat ID."""
    if not conversations:
        st.caption("Your recent conversations will appear here.")
        return None

    selected_id: Optional[str] = None
    for idx, conv in enumerate(reversed(conversations)):
        conv_id = str(conv.get("id", f"chat_{idx}"))
        title = str(conv.get("title", "Untitled conversation"))
        msg_count = len(conv.get("messages", []))
        is_active = conv_id == active_chat_id
        prefix = "● " if is_active else ""
        label = f"{prefix}{title}"
        if st.button(
            label,
            key=f"qd_hist_{conv_id}",
            help=f"{msg_count} message(s)",
            use_container_width=True,
        ):
            selected_id = conv_id
    return selected_id


def render_top_workspace_bar(
    model_name: str,
    api_ready: bool,
    processed_files: Sequence[Dict[str, Any]],
    total_chunks: int,
) -> None:
    """Render the clean full-width workspace status bar."""
    doc_count = len(processed_files)
    doc_pill = (
        f'<span class="qd-pill qd-pill-ready"><span class="qd-dot qd-dot-green"></span>{doc_count} PDF(s) · {total_chunks} chunks</span>'
        if doc_count > 0
        else '<span class="qd-pill"><span class="qd-dot qd-dot-amber"></span>No document indexed</span>'
    )
    api_pill = (
        f'<span class="qd-pill qd-pill-indigo"><span class="qd-dot qd-dot-indigo"></span>{html.escape(model_name)}</span>'
        if api_ready
        else '<span class="qd-pill qd-pill-warn"><span class="qd-dot qd-dot-amber"></span>API key missing</span>'
    )

    st.markdown(
        f"""
        <div class="qd-topbar">
            <div class="qd-topbar-left">
                <span class="qd-topbar-title">QueryDocs Workspace</span>
                {doc_pill}
                {api_pill}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_welcome_screen(has_documents: bool) -> Optional[str]:
    """Render the QueryDocs welcome hero and suggested question cards."""
    status_badge = (
        "Documents indexed — ask a question or pick a prompt below"
        if has_documents
        else "Upload a PDF in the sidebar to start asking questions"
    )
    st.markdown(
        f"""
        <div class="qd-hero">
            <div class="qd-hero-badge">{SPARK_ICON_SVG}<span>QueryDocs · {html.escape(status_badge)}</span></div>
            <h1>Every document has answers.</h1>
            <p>Upload your documents and uncover the knowledge within them. Ask follow-up questions, verify page-level citations, and explore insights in seconds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div style="max-width:740px;margin:0 auto 0.5rem auto;"><div class="qd-section-label" style="text-align:center;">Suggested questions</div></div>',
        unsafe_allow_html=True,
    )

    clicked_prompt: Optional[str] = None
    col_l, col_c, col_r = st.columns([0.5, 5, 0.5])
    with col_c:
        row1 = st.columns(2)
        row2 = st.columns(2)
        cards = [row1[0], row1[1], row2[0], row2[1]]
        for idx, question in enumerate(SUGGESTED_QUESTIONS):
            with cards[idx]:
                if st.button(
                    question,
                    key=f"qd_suggest_{idx}",
                    use_container_width=True,
                ):
                    clicked_prompt = question
    return clicked_prompt


def render_copy_button(text: str, key_suffix: str) -> None:
    """Render a compact dark-mode clipboard copy button via st.iframe."""
    payload = json.dumps(text).replace("</", "<\\/")
    button_id = f"copy_btn_{key_suffix}"
    st.iframe(
        f"""
        <style>html,body{{margin:0;padding:0;background:transparent;overflow:hidden;}}</style>
        <div style="margin:0;padding:0;display:flex;align-items:center;">
          <button id="{button_id}" onclick='copyText_{key_suffix}()'
            style="
              display:inline-flex;align-items:center;gap:6px;
              background:#121620;color:#D1D5DB;border:1px solid rgba(255,255,255,0.10);
              border-radius:8px;padding:5px 11px;font-size:12px;font-weight:500;
              font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;
              cursor:pointer;transition:all 0.16s ease;
            "
            onmouseover="this.style.background='#1D2333';this.style.borderColor='rgba(255,255,255,0.22)';"
            onmouseout="this.style.background='#121620';this.style.borderColor='rgba(255,255,255,0.10)';"
          >
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <rect width="14" height="14" x="8" y="8" rx="2" ry="2"/>
              <path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>
            </svg>
            <span id="{button_id}_lbl">Copy</span>
          </button>
        </div>
        <script>
          function copyText_{key_suffix}() {{
            const text = {payload};
            const lbl = document.getElementById("{button_id}_lbl");
            if (navigator.clipboard && navigator.clipboard.writeText) {{
              navigator.clipboard.writeText(text).then(() => {{
                lbl.textContent = "Copied!";
                setTimeout(() => lbl.textContent = "Copy", 1600);
              }}).catch(() => fallbackCopy(text, lbl));
            }} else {{
              fallbackCopy(text, lbl);
            }}
          }}
          function fallbackCopy(text, lbl) {{
            const ta = document.createElement("textarea");
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            try {{ document.execCommand("copy"); lbl.textContent = "Copied!"; }}
            catch (e) {{ lbl.textContent = "Failed"; }}
            document.body.removeChild(ta);
            setTimeout(() => lbl.textContent = "Copy", 1600);
          }}
        </script>
        """,
        height=36,
    )


def render_source_citations(sources: Sequence[Dict[str, Any]]) -> None:
    """Render compact citation pills and expandable excerpt details below AI answers."""
    if not sources:
        return

    chips_html = []
    for cite in sources:
        src = html.escape(str(cite.get("source", "Document")))
        pg = html.escape(str(cite.get("page", "?")))
        chips_html.append(
            f'<span class="qd-citation-chip">{BOOK_ICON_SVG}<span>{src} · p.{pg}</span></span>'
        )

    st.markdown(
        f'<div class="qd-citations-row">{"".join(chips_html)}</div>',
        unsafe_allow_html=True,
    )

    with st.expander(f"Source Excerpts ({len(sources)})", expanded=False):
        for cite in sources:
            src = str(cite.get("source", "Document"))
            pg = cite.get("page", "?")
            st.markdown(f"**{src} — Page {pg}**")
            for snippet in cite.get("snippets", []):
                preview = snippet if len(snippet) <= 360 else f"{snippet[:360]}..."
                st.caption(preview)


def render_chat_messages(messages: Sequence[Dict[str, Any]]) -> Optional[int]:
    """Render styled user and assistant message cards, returning message index to regenerate."""
    regenerate_idx: Optional[int] = None

    for idx, msg in enumerate(messages):
        role = msg.get("role", "user")
        content = msg.get("content", "")
        sources = msg.get("sources", [])

        if role == "user":
            with st.container(key=f"qd_user_{idx}"):
                st.markdown(
                    f"""
                    <div class="qd-msg-header">
                        <span class="qd-avatar qd-avatar-user">{USER_ICON_SVG}</span>
                        <span class="qd-sender">You</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(content)
        else:
            with st.container(key=f"qd_ai_{idx}"):
                st.markdown(
                    f"""
                    <div class="qd-msg-header">
                        <span class="qd-avatar qd-avatar-ai">{SPARK_ICON_SVG}</span>
                        <span class="qd-sender">QueryDocs</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(content)
                render_source_citations(sources)

                act_col1, act_col2, _ = st.columns([1.15, 1.35, 5.5], vertical_alignment="center")
                with act_col1:
                    render_copy_button(content, f"msg_{idx}")
                with act_col2:
                    if idx > 0 and messages[idx - 1].get("role") == "user":
                        if st.button("Regenerate", key=f"qd_regen_{idx}", use_container_width=True):
                            regenerate_idx = idx

    return regenerate_idx
