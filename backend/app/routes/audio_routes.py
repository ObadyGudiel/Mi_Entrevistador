from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid
import os
import assemblyai as aai
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

AUDIO_DIR = Path("uploads/audio")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")

if ASSEMBLYAI_API_KEY:
    aai.settings.api_key = ASSEMBLYAI_API_KEY


@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    try:
        print("===== RECIBIENDO AUDIO =====")
        print("Nombre del archivo:", file.filename)
        print("Content-Type:", file.content_type)

        if not ASSEMBLYAI_API_KEY:
            raise HTTPException(
                status_code=500,
                detail="No está configurada la variable ASSEMBLYAI_API_KEY en backend/.env"
            )

        file_extension = Path(file.filename).suffix

        if not file_extension:
            file_extension = ".webm"

        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = AUDIO_DIR / unique_filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_size = file_path.stat().st_size

        print("Archivo guardado en:", file_path)
        print("Tamaño del archivo:", file_size, "bytes")

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="El audio llegó vacío. Graba unos segundos antes de detener."
            )

        config = aai.TranscriptionConfig(
            speech_models=["universal-3-pro", "universal-2"],
            language_detection=True
        )

        transcriber = aai.Transcriber(config=config)
        transcript = transcriber.transcribe(str(file_path))

        if transcript.error:
            print("Error AssemblyAI:", transcript.error)
            raise HTTPException(
                status_code=500,
                detail=f"AssemblyAI no pudo transcribir el audio: {transcript.error}"
            )

        text = transcript.text or ""

        print("Transcripción:", text)

        return {
            "message": "Audio transcrito correctamente",
            "transcription": text
        }

    except HTTPException:
        raise

    except Exception as e:
        print("ERROR GENERAL EN /audio/transcribe:", str(e))

        raise HTTPException(
            status_code=500,
            detail=f"Error interno al transcribir audio: {str(e)}"
        )