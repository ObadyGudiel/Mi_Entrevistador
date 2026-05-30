from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def extract_text_from_docx(path: str) -> str:
    document = Document(path)
    return "
".join([p.text for p in document.paragraphs])


def extract_text(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    if suffix == ".docx":
        return extract_text_from_docx(path)
    if suffix == ".txt":
        return Path(path).read_text(encoding="utf-8")
    raise ValueError("Formato no soportado")
