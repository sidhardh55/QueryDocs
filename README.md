# QueryDocs – AI-Powered Document Question Answering System

**Every document has answers.**

QueryDocs is an intelligent AI workspace to upload, explore, understand, and interact with PDF documents using **Retrieval-Augmented Generation (RAG)**, **LangChain**, **HuggingFace Sentence Transformers**, **FAISS**, **Google Gemini API**, and **Streamlit**.

**Live Demo:** https://querydocs-8duffvecjmkyztjbczxvcz.streamlit.app

## Project Structure

```text
Document Rag/
├── .streamlit/
│   └── config.toml               # Dark theme & Streamlit UI configuration
├── app.py                        # QueryDocs Streamlit workspace
├── requirements.txt              # Python dependencies
├── .env                          # Local API keys (gitignored)
├── .env.example                  # Template for required environment variables
├── .gitignore                    # Files/folders excluded from Git
├── ui/
│   ├── __init__.py               # Frontend UI package
│   ├── styles.py                 # Dark-mode SaaS CSS design system & SVG icons
│   └── components.py             # Sidebar, welcome hero, and chat cards
├── backend/
│   ├── __init__.py               # Marks backend as a Python package
│   ├── document_loader.py        # PDF text & metadata extraction
│   ├── text_splitter.py          # Chunking extracted document text
│   ├── embeddings.py             # Local HuggingFace embedding model wrapper
│   ├── vector_store.py           # FAISS index creation & similarity search
│   └── rag_pipeline.py           # Gemini LLM prompt & RAG orchestration
└── data/
    └── uploaded_documents/       # Temporary/uploaded PDF storage
```

## Setup Instructions

1. **Create and activate a virtual environment** (Python 3.12 recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure environment variables**:
   Add your Google Gemini API key to `.env`:
   ```env
   GOOGLE_API_KEY=your_actual_api_key
   ```
4. **Run the app**:
   ```powershell
   streamlit run app.py
   ```
