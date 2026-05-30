from app.config import settings


async def synthesize_speech(text: str) -> bytes:
    """
    Servicio base para Cartesia.
    En la implementación final, aquí se enviará texto a Cartesia y se devolverá audio.
    """
    if not settings.cartesia_api_key:
        return b""

    return b""
