from fastapi import APIRouter, UploadFile, File, Form
from pathlib import Path
import shutil
from sqlalchemy import text

from app.database import SessionLocal, is_database_configured

router = APIRouter()

UPLOAD_DIR = Path("uploads")
CV_DIR = UPLOAD_DIR / "cvs"
JOB_DIR = UPLOAD_DIR / "jobs"

CV_DIR.mkdir(parents=True, exist_ok=True)
JOB_DIR.mkdir(parents=True, exist_ok=True)


def extract_text_from_file(file_path: Path):
    suffix = file_path.suffix.lower()

    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(file_path))
            text = ""

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            return text.strip()
        except Exception as e:
            return f"No se pudo leer el PDF: {str(e)}"

    if suffix == ".docx":
        try:
            from docx import Document

            document = Document(str(file_path))
            paragraphs = []

            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    paragraphs.append(paragraph.text.strip())

            return "\n".join(paragraphs)
        except Exception as e:
            return f"No se pudo leer el DOCX: {str(e)}"

    return "Formato no soportado. Usa PDF, DOCX o TXT."


async def save_and_process_file(file: UploadFile, folder: Path):
    file_path = folder / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    extracted_text = extract_text_from_file(file_path)

    return {
        "file_name": file.filename,
        "file_path": str(file_path),
        "text_length": len(extracted_text),
        "extracted_text": extracted_text[:500],
        "full_text": extracted_text
    }


def save_document_db(interview_id: int, document_type: str, result: dict):
    if not interview_id or not is_database_configured():
        return

    db = SessionLocal()
    try:
        db.execute(
            text(
                """
                INSERT INTO documents (interview_id, document_type, file_name, extracted_text)
                VALUES (:interview_id, :document_type, :file_name, :extracted_text)
                """
            ),
            {
                "interview_id": interview_id,
                "document_type": document_type,
                "file_name": result["file_name"],
                "extracted_text": result["full_text"],
            },
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"[DB] Error guardando documento: {exc}", flush=True)
    finally:
        db.close()


@router.post("/upload-cv")
async def upload_cv_without_id(
    interview_id: int = Form(default=None),
    file: UploadFile = File(...),
):
    result = await save_and_process_file(file, CV_DIR)
    save_document_db(interview_id, "cv", result)

    return {
        "message": "CV procesado correctamente",
        **result
    }


@router.post("/upload-cv/{interview_id}")
async def upload_cv_with_id(interview_id: int, file: UploadFile = File(...)):
    result = await save_and_process_file(file, CV_DIR)
    save_document_db(interview_id, "cv", result)

    return {
        "message": "CV procesado correctamente",
        "interview_id": interview_id,
        **result
    }


@router.post("/upload-job")
async def upload_job_without_id(
    interview_id: int = Form(default=None),
    file: UploadFile = File(...),
):
    result = await save_and_process_file(file, JOB_DIR)
    save_document_db(interview_id, "job_description", result)

    return {
        "message": "Descripción del puesto procesada correctamente",
        **result
    }


@router.post("/upload-job/{interview_id}")
async def upload_job_with_id(interview_id: int, file: UploadFile = File(...)):
    result = await save_and_process_file(file, JOB_DIR)
    save_document_db(interview_id, "job_description", result)

    return {
        "message": "Descripción del puesto procesada correctamente",
        "interview_id": interview_id,
        **result
    }
