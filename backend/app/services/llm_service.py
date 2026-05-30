from app.config import settings


def generate_question(cv_context: str, job_context: str, previous_answers: list | None = None) -> str:
    # Aquí se conectará el LLM.
    return "Pregunta técnica generada de ejemplo basada en el CV y la descripción del puesto."


def evaluate_answer(question: str, answer: str) -> dict:
    return {
        "score": 80,
        "feedback": "Respuesta aceptable, con puntos a mejorar.",
    }
