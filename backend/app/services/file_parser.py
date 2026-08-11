"""
services/file_parser.py — Extract plain text from uploaded complaint documents.

Supports: PDF, DOCX, TXT, EML (email files).
The assignment explicitly states production-grade OCR is NOT required.
We use simple text extraction (pypdf for PDFs, python-docx for DOCX).
Image-only PDFs will return empty/minimal text — that's acceptable for the demo.

Each extractor returns a plain string of the document's text content.
"""
import io
import email
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_text_from_bytes(content: bytes, filename: str) -> str:
    """
    Route extraction based on file extension.
    Returns plain text string ready to feed into the LangGraph intake node.
    """
    ext = Path(filename).suffix.lower()
    extractors = {
        ".pdf": _extract_pdf,
        ".docx": _extract_docx,
        ".txt": _extract_txt,
        ".eml": _extract_eml,
    }
    extractor = extractors.get(ext)
    if not extractor:
        raise ValueError(
            f"Unsupported file type '{ext}'. "
            "Supported: PDF, DOCX, TXT, EML"
        )
    text = extractor(content)
    if not text.strip():
        logger.warning(f"File '{filename}' yielded no extractable text (image-only PDF?)")
    return text


def _extract_pdf(content: bytes) -> str:
    """Extract text from PDF using pypdf (pure Python, no system deps)."""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(content))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n".join(pages)
    except ImportError:
        # Fall back to reportlab-extracted text if pypdf not installed
        logger.error("pypdf not installed. Install it: pip install pypdf")
        raise


def _extract_docx(content: bytes) -> str:
    """Extract text from DOCX using python-docx."""
    from docx import Document
    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def _extract_txt(content: bytes) -> str:
    """Decode plain text — tries UTF-8 then falls back to latin-1."""
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("latin-1")


def _extract_eml(content: bytes) -> str:
    """
    Extract text body from an EML (RFC 2822) email file.
    Handles multipart emails by joining all text/plain parts.
    """
    msg = email.message_from_bytes(content)
    parts = []

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                charset = part.get_content_charset() or "utf-8"
                try:
                    parts.append(part.get_payload(decode=True).decode(charset))
                except Exception:
                    parts.append(part.get_payload(decode=True).decode("latin-1"))
    else:
        charset = msg.get_content_charset() or "utf-8"
        try:
            parts.append(msg.get_payload(decode=True).decode(charset))
        except Exception:
            parts.append(msg.get_payload(decode=True).decode("latin-1"))

    # Prepend email headers (From, Subject, Date) as useful context for the LLM
    headers = []
    for header in ["From", "To", "Subject", "Date"]:
        val = msg.get(header)
        if val:
            headers.append(f"{header}: {val}")

    return "\n".join(headers) + "\n\n" + "\n".join(parts)
