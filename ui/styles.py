"""Design system CSS and Lucide-style SVG icons for QueryDocs."""

import streamlit as st


LOGO_SVG = """
<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="qdGrad" x1="2" y1="2" x2="26" y2="26" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#818CF8"/>
      <stop offset="100%" stop-color="#4F46E5"/>
    </linearGradient>
  </defs>
  <rect width="28" height="28" rx="8" fill="url(#qdGrad)"/>
  <path d="M9.5 8.25H15.25L18.75 11.75V19.25C18.75 19.8023 18.3023 20.25 17.75 20.25H9.5C8.94772 20.25 8.5 19.8023 8.5 19.25V9.25C8.5 8.69772 8.94772 8.25 9.5 8.25Z" stroke="white" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M15 8.5V12H18.5" stroke="white" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M11.25 14.5H16" stroke="white" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M11.25 17.25H14.25" stroke="white" stroke-width="1.5" stroke-linecap="round"/>
</svg>
"""

PDF_ICON_SVG = """
<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#818CF8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
  <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/>
  <polyline points="14 2 14 8 20 8"/>
  <line x1="8" y1="13" x2="16" y2="13"/>
  <line x1="8" y1="17" x2="13" y2="17"/>
</svg>
"""

SPARK_ICON_SVG = """
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#A5B4FC" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
  <path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>
</svg>
"""

USER_ICON_SVG = """
<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#E5E7EB" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
  <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>
  <circle cx="12" cy="7" r="4"/>
</svg>
"""

CHAT_ICON_SVG = """
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
</svg>
"""

PANEL_ICON_SVG = """
<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <rect width="18" height="18" x="3" y="3" rx="2"/>
  <path d="M15 3v18"/>
</svg>
"""

BOOK_ICON_SVG = """
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#818CF8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
  <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>
</svg>
"""


GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg-canvas: #0B0D12;
  --bg-sidebar: #0E1118;
  --bg-surface: #121620;
  --bg-elevated: #171C28;
  --bg-hover: #1D2333;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --border-accent: rgba(99, 102, 241, 0.35);
  --text-primary: #F3F4F6;
  --text-secondary: #9CA3AF;
  --text-muted: #6B7280;
  --accent-indigo: #6366F1;
  --accent-soft: rgba(99, 102, 241, 0.14);
  --success-green: #10B981;
  --warning-amber: #F59E0B;
  --error-red: #EF4444;
}

html, body, [class*="css"] {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

/* Main App Canvas */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(900px 420px at 50% -120px, rgba(99, 102, 241, 0.11), transparent 70%),
    var(--bg-canvas) !important;
  color: var(--text-primary);
}

[data-testid="stHeader"] {
  background: transparent !important;
  border-bottom: none !important;
  pointer-events: none;
}
[data-testid="stHeader"] button {
  pointer-events: auto;
}

/* Hide default Streamlit menu & footer */
#MainMenu, footer, [data-testid="stToolbar"] {
  visibility: hidden !important;
  height: 0 !important;
}

[data-testid="stMainBlockContainer"],
[data-testid="stAppViewContainer"] > section.main .block-container {
  padding-top: 3.6rem !important;
  padding-bottom: 5.5rem !important;
  padding-left: 2rem !important;
  padding-right: 2rem !important;
  max-width: 960px !important;
}

/* Sidebar Surface */
[data-testid="stSidebar"] {
  background-color: var(--bg-sidebar) !important;
  border-right: 1px solid var(--border-subtle) !important;
}

[data-testid="stSidebar"] .block-container {
  padding-top: 1.1rem !important;
  padding-bottom: 1.5rem !important;
}

/* Scrollbar */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 999px;
}
::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.22);
}

/* Brand Header */
.qd-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 0.25rem 0 0.75rem 0;
}
.qd-brand-title {
  font-size: 1.05rem;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: var(--text-primary);
  line-height: 1.15;
}
.qd-brand-sub {
  font-size: 0.73rem;
  color: var(--text-secondary);
  margin-top: 1px;
}

/* Section Labels */
.qd-section-label {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
  margin: 0.9rem 0 0.45rem 0;
}

/* Top Workspace Header */
.qd-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.65rem 1rem;
  margin-bottom: 1.15rem;
  background: rgba(18, 22, 32, 0.75);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  backdrop-filter: blur(10px);
}
.qd-topbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.qd-topbar-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-primary);
}
.qd-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
}
.qd-pill-ready {
  background: rgba(16, 185, 129, 0.12);
  border-color: rgba(16, 185, 129, 0.28);
  color: #6EE7B7;
}
.qd-pill-warn {
  background: rgba(245, 158, 11, 0.12);
  border-color: rgba(245, 158, 11, 0.28);
  color: #FCD34D;
}
.qd-pill-indigo {
  background: var(--accent-soft);
  border-color: var(--border-accent);
  color: #C7D2FE;
}
.qd-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: inline-block;
}
.qd-dot-green { background: #10B981; box-shadow: 0 0 8px rgba(16, 185, 129, 0.6); }
.qd-dot-amber { background: #F59E0B; }
.qd-dot-indigo { background: #818CF8; }

/* Welcome Hero */
.qd-hero {
  text-align: center;
  max-width: 680px;
  margin: 2.2rem auto 1.6rem auto;
  padding: 0.5rem 1rem;
}
.qd-hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 0.76rem;
  font-weight: 500;
  background: var(--accent-soft);
  border: 1px solid var(--border-accent);
  color: #C7D2FE;
  margin-bottom: 1rem;
}
.qd-hero h1 {
  font-size: clamp(1.9rem, 3.2vw, 2.65rem);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1.15;
  margin: 0 0 0.75rem 0;
  background: linear-gradient(135deg, #FFFFFF 0%, #D1D5DB 55%, #A5B4FC 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.qd-hero p {
  font-size: 0.98rem;
  color: var(--text-secondary);
  line-height: 1.55;
  margin: 0;
}

/* Sidebar Document List Items */
.qd-doc-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  margin-bottom: 6px;
  border-radius: 9px;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  transition: border-color 0.18s ease, background 0.18s ease;
}
.qd-doc-item:hover {
  border-color: rgba(255, 255, 255, 0.15);
  background: var(--bg-elevated);
}
.qd-doc-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.qd-doc-name {
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.qd-doc-meta {
  font-size: 0.7rem;
  color: var(--text-muted);
}

/* Upload Hint Box */
.qd-upload-meta {
  font-size: 0.72rem;
  color: var(--text-muted);
  margin-top: 0.3rem;
  margin-bottom: 0.65rem;
  line-height: 1.45;
}

/* Buttons */
.stButton > button {
  border-radius: 9px !important;
  border: 1px solid var(--border-subtle) !important;
  background: var(--bg-surface) !important;
  color: var(--text-primary) !important;
  font-weight: 500 !important;
  font-size: 0.83rem !important;
  padding: 0.48rem 0.85rem !important;
  transition: all 0.18s ease !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.25) !important;
}
.stButton > button:hover {
  background: var(--bg-hover) !important;
  border-color: rgba(255, 255, 255, 0.18) !important;
  transform: translateY(-1px);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
  border: 1px solid rgba(129, 140, 248, 0.45) !important;
  color: #FFFFFF !important;
  box-shadow: 0 4px 14px rgba(79, 70, 229, 0.28) !important;
}
.stButton > button[kind="primary"]:hover {
  background: linear-gradient(135deg, #7477F4 0%, #5B53EC 100%) !important;
  box-shadow: 0 6px 18px rgba(79, 70, 229, 0.38) !important;
}

/* File Uploader */
[data-testid="stFileUploader"] section {
  background: rgba(18, 22, 32, 0.75) !important;
  border: 1px dashed rgba(99, 102, 241, 0.35) !important;
  border-radius: 12px !important;
  padding: 0.85rem !important;
  transition: border-color 0.2s ease, background 0.2s ease !important;
}
[data-testid="stFileUploader"] section:hover {
  border-color: rgba(129, 140, 248, 0.7) !important;
  background: rgba(23, 28, 40, 0.9) !important;
}

/* Chat Messages */
.qd-msg-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 0.45rem;
}
.qd-avatar {
  width: 24px;
  height: 24px;
  border-radius: 7px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.qd-avatar-user {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
}
.qd-avatar-ai {
  background: var(--accent-soft);
  border: 1px solid var(--border-accent);
}
.qd-sender {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--text-primary);
}
.qd-msg-user {
  background: linear-gradient(180deg, rgba(28, 34, 49, 0.92) 0%, rgba(22, 27, 40, 0.92) 100%);
  border: 1px solid rgba(99, 102, 241, 0.24);
  border-radius: 14px;
  padding: 0.9rem 1.1rem;
  margin-bottom: 0.75rem;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.22);
}
.qd-msg-ai {
  background: rgba(18, 22, 32, 0.72);
  border: 1px solid var(--border-subtle);
  border-radius: 14px;
  padding: 1rem 1.15rem;
  margin-bottom: 0.45rem;
  box-shadow: 0 6px 22px rgba(0, 0, 0, 0.25);
}

/* Container-keyed message cards & panels */
[class*="st-key-qd_user_"] {
  background: linear-gradient(180deg, rgba(28, 34, 49, 0.92) 0%, rgba(22, 27, 40, 0.92) 100%) !important;
  border: 1px solid rgba(99, 102, 241, 0.28) !important;
  border-radius: 14px !important;
  padding: 0.9rem 1.1rem !important;
  margin-bottom: 0.75rem !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.22) !important;
}
[class*="st-key-qd_ai_"] {
  background: rgba(18, 22, 32, 0.78) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: 14px !important;
  padding: 1rem 1.15rem !important;
  margin-bottom: 0.85rem !important;
  box-shadow: 0 6px 22px rgba(0, 0, 0, 0.25) !important;
}
[class*="st-key-qd_panel_"] {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: 14px !important;
  padding: 1rem !important;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.24) !important;
}

/* Citations Grid */
.qd-citations-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 0.55rem;
  margin-bottom: 0.25rem;
}
.qd-citation-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 8px;
  background: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.26);
  color: #C7D2FE;
  font-size: 0.74rem;
  font-weight: 500;
}

/* Right Information Panel */
.qd-panel-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 13px;
  padding: 0.95rem 1rem;
  margin-bottom: 0.85rem;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.24);
}
.qd-panel-title {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0.65rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.qd-stat-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  margin-top: 0.6rem;
}
.qd-stat-box {
  background: rgba(255, 255, 255, 0.025);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 9px;
  padding: 0.55rem 0.7rem;
}
.qd-stat-val {
  font-size: 1rem;
  font-weight: 650;
  color: var(--text-primary);
  line-height: 1.2;
}
.qd-stat-lbl {
  font-size: 0.68rem;
  color: var(--text-muted);
  margin-top: 2px;
}
.qd-ref-card {
  background: rgba(255, 255, 255, 0.025);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 10px;
  padding: 0.65rem 0.75rem;
  margin-bottom: 0.55rem;
}
.qd-ref-head {
  font-size: 0.75rem;
  font-weight: 600;
  color: #C7D2FE;
  margin-bottom: 0.3rem;
}
.qd-ref-body {
  font-size: 0.74rem;
  color: var(--text-secondary);
  line-height: 1.45;
}

/* Chat Input */
[data-testid="stChatInput"] {
  background: var(--bg-elevated) !important;
  border: 1px solid rgba(255, 255, 255, 0.11) !important;
  border-radius: 14px !important;
  box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35) !important;
}
[data-testid="stChatInput"]:focus-within {
  border-color: rgba(99, 102, 241, 0.6) !important;
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.18), 0 8px 28px rgba(0, 0, 0, 0.4) !important;
}
[data-testid="stChatInput"] textarea {
  color: var(--text-primary) !important;
  font-size: 0.92rem !important;
}
[data-testid="stChatInputSubmitButton"] {
  background: var(--accent-indigo) !important;
  color: white !important;
  border-radius: 9px !important;
}

/* Code Blocks & Expanders */
pre, code {
  font-family: 'JetBrains Mono', monospace !important;
}
[data-testid="stExpander"] {
  background: rgba(18, 22, 32, 0.65) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: 10px !important;
}

/* Responsive tweaks */
@media (max-width: 900px) {
  .block-container {
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }
  .qd-hero {
    margin: 1rem auto 1rem auto;
  }
}
</style>
"""


def inject_styles() -> None:
    """Inject the QueryDocs dark theme design system CSS."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
