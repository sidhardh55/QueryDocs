"""PDF document loading and metadata normalization."""

from pathlib import Path
from typing import Iterable, List, Union

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf(file_path: Union[str, Path]) -> List[Document]:
    """Load a PDF file and return normalized Document pages.

    Validates that the file exists, has a ``.pdf`` extension, and contains
    extractable text. Normalizes ``source`` to the clean filename and ``page``
    to a 1-based page number.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got '{path.suffix or 'no extension'}': {path.name}")

    try:
        loader = PyPDFLoader(str(path))
        pages = loader.load()
    except Exception as exc:
        raise ValueError(f"Failed to read PDF '{path.name}': {exc}") from exc

    normalized_pages: List[Document] = []
    for idx, doc in enumerate(pages):
        content = (doc.page_content or "").strip()
        if not content:
            continue

        metadata = dict(doc.metadata or {})
        raw_page = metadata.get("page")
        page_number = int(raw_page) + 1 if isinstance(raw_page, (int, float)) else idx + 1

        metadata["source"] = path.name
        metadata["page"] = page_number

        normalized_pages.append(Document(page_content=content, metadata=metadata))

    if not normalized_pages:
        raise ValueError(
            f"No extractable text found in '{path.name}'. "
            "The PDF may be scanned, image-only, or empty."
        )

    return normalized_pages


def load_pdfs(file_paths: Iterable[Union[str, Path]]) -> List[Document]:
    """Load multiple PDF files and return all normalized Document pages."""
    all_pages: List[Document] = []
    for file_path in file_paths:
        all_pages.extend(load_pdf(file_path))
    return all_pages
