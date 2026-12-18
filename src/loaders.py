"""Finds supported documents and extracts their text."""
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from src.logger import get_logger

logger = get_logger(__name__)


class DocumentLoadError(Exception):
    """Raised when a file cannot be read or contains no text."""


def _read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _read_docx(path: Path) -> str:
    document = Document(str(path))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


READERS = {".txt": _read_txt, ".pdf": _read_pdf, ".docx": _read_docx}


def find_documents(folder: Path) -> list[Path]:
    """Return supported files in the folder, logging any that are skipped."""
    if not folder.exists():
        raise FileNotFoundError(f"Data folder not found: {folder}")

    supported = []
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        if path.suffix.lower() in READERS:
            supported.append(path)
        else:
            logger.warning("Skipping unsupported file: %s", path.name)
    return supported


def load_document(path: Path) -> str:
    """Extract text from one file or raise DocumentLoadError."""
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        raise DocumentLoadError(f"Unsupported file type: {path.suffix}")
    try:
        text = reader(path)
    except Exception as exc:
        raise DocumentLoadError(f"Could not read {path.name}: {exc}") from exc

    text = text.strip()
    if not text:
        raise DocumentLoadError(f"No text found in {path.name} (it may be a scanned image)")
    return text