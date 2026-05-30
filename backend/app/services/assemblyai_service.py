from app.config import settings


async def transcribe_audio_file(file_path: str) -> str:
    """
    Servicio base para AssemblyAI.
    En la implementación final, aquí se enviará el archivo de audio a AssemblyAI.
    """
    if not settings.assemblyai_api_key:
        return "Falta configurar ASSEMBLYAI_API_KEY."

    return "Transcripción pendiente de implementación con AssemblyAI."
