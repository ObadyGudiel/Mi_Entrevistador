import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY", "")
ASSEMBLYAI_SPEECH_MODEL = os.getenv("ASSEMBLYAI_SPEECH_MODEL", "universal")
ASSEMBLYAI_STREAMING_LANGUAGE = os.getenv("ASSEMBLYAI_STREAMING_LANGUAGE", "es")

CARTESIA_API_KEY = os.getenv("CARTESIA_API_KEY", "")
CARTESIA_VOICE_ID = os.getenv("CARTESIA_VOICE_ID", "")
CARTESIA_LANGUAGE = os.getenv("CARTESIA_LANGUAGE", "es")

DATABASE_URL = os.getenv("DATABASE_URL", "")
VECTORSTORE_PATH = os.getenv("VECTORSTORE_PATH", "./app/vectorstore/chroma")