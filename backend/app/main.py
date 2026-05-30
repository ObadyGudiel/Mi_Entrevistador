from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import interview_routes
from app.routes import document_routes
from app.routes import audio_routes
from app.routes import report_routes
from app.routes import twilio_routes

app = FastAPI(
    title="AI Technical Interviewer",
    description="Backend para entrevistas técnicas por voz con IA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interview_routes.router, prefix="/interviews", tags=["Interviews"])
app.include_router(document_routes.router, prefix="/documents", tags=["Documents"])
app.include_router(audio_routes.router, prefix="/audio", tags=["Audio"])
app.include_router(report_routes.router, prefix="/reports", tags=["Reports"])
app.include_router(twilio_routes.router, prefix="/twilio", tags=["Twilio"])


@app.get("/")
def root():
    return {
        "message": "API del Entrevistador Técnico IA funcionando correctamente"
    }
