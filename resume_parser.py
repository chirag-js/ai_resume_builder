"""resume_parser.py

Handles reading resumes in PDF, DOCX, or TXT format and returning raw text.
"""

from io import BytesIO

from docx import Document
from pypdf import PdfReader


def extract_pdf(file_bytes: bytes) -> str:
    """Extract text from every page of a PDF."""
    reader = PdfReader(BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_docx(file_bytes: bytes) -> str:
    """Extract text from every paragraph of a DOCX file."""
    document = Document(BytesIO(file_bytes))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def extract_txt(file_bytes: bytes) -> str:
    """Decode a plain text file."""
    return file_bytes.decode("utf-8", errors="ignore")


def extract_text(uploaded_file) -> str:
    """Extract raw text from a Streamlit UploadedFile (PDF, DOCX, or TXT)."""
    file_bytes = uploaded_file.getvalue()
    extension = uploaded_file.name.lower().split(".")[-1]

    if extension == "pdf":
        return extract_pdf(file_bytes)
    if extension == "docx":
        return extract_docx(file_bytes)
    if extension == "txt":
        return extract_txt(file_bytes)

    raise ValueError("Unsupported file type. Please upload PDF, DOCX, or TXT.")