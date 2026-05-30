import random
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from app.database import SessionLocal, is_database_configured

router = APIRouter()

interviews_db = {}
questions_db = {}
answers_db = {}
counter = 1


QUESTION_BANK = {
    "experience": [
        "Hola {candidate_name}. Para iniciar la entrevista para el puesto de {position_title}, cuentame brevemente sobre tu experiencia relacionada con este puesto.",
        "Cuentame sobre un proyecto o practica donde hayas usado conocimientos relacionados con {position_title}.",
        "Que parte de tu experiencia consideras mas relevante para el puesto de {position_title}?",
        "Que herramientas o tecnologias has usado que se relacionen con {position_title}?",
    ],
    "postgresql": [
        "Que diferencia hay entre una llave primaria y una llave foranea?",
        "Como disenarias una tabla para almacenar usuarios?",
        "Que harias para optimizar una consulta SQL lenta?",
        "Que es un indice y cuando lo usarias?",
        "Cual es la diferencia entre INNER JOIN y LEFT JOIN?",
        "Como evitarias datos duplicados en una tabla?",
        "Que entiendes por normalizacion de bases de datos?",
        "Que harias si una tabla empieza a crecer demasiado?",
        "Como manejarias relaciones entre usuarios, roles y permisos?",
        "Que buenas practicas aplicarias al crear una base de datos?",
    ],
    "backend": [
        "Como estructurarias una API REST basica?",
        "Que metodos HTTP conoces y para que sirven?",
        "Como validarias los datos que llegan a una API?",
        "Como manejarias errores en un endpoint?",
        "Que medidas basicas aplicarias para proteger una API?",
        "Como conectarias FastAPI con PostgreSQL?",
        "Como organizarias un proyecto backend?",
        "Que harias si un endpoint responde muy lento?",
    ],
    "general": [
        "Como analizas un problema tecnico antes de empezar a programar?",
        "Que haces cuando no entiendes un error en tu codigo?",
        "Como pruebas que una solucion funciona correctamente?",
        "Que buenas practicas sigues para mantener codigo claro?",
        "Como explicarias una solucion tecnica a una persona no tecnica?",
    ],
    "problem_solving": [
        "Si una funcionalidad falla en produccion, que pasos seguirias para encontrar la causa?",
        "Si una consulta o endpoint tarda demasiado, como investigarias el problema?",
        "Si recibes datos incompletos de un usuario, como deberia responder el sistema?",
        "Describe como resolverias un caso donde dos usuarios modifican la misma informacion al mismo tiempo.",
    ],
    "closing": [
        "Para finalizar, por que consideras que eres una buena opcion para este puesto?",
        "Que tema tecnico te gustaria seguir fortaleciendo para este puesto?",
        "Que aportarias al equipo si fueras seleccionado para este puesto?",
    ],
}


class InterviewCreate(BaseModel):
    candidate_name: str
    position_title: str
    level: Optional[str] = "Junior"


class AnswerCreate(BaseModel):
    question_id: int
    transcription: str


def execute_db(statement, params=None, fetch_one=False, fetch_all=False):
    if not is_database_configured():
        return None

    db = SessionLocal()
    try:
        result = db.execute(text(statement), params or {})

        if fetch_one:
            data = result.fetchone()
        elif fetch_all:
            data = result.fetchall()
        else:
            data = None

        db.commit()
        return data
    except Exception as exc:
        db.rollback()
        print(f"[DB] Error: {exc}", flush=True)
        return None
    finally:
        db.close()


def update_interview_status_db(interview_id: int, status: str):
    execute_db(
        "UPDATE interviews SET status = :status WHERE id = :interview_id",
        {"status": status, "interview_id": interview_id},
    )


def insert_question_db(interview_id: int, question_text: str, question_type: str):
    row = execute_db(
        """
        INSERT INTO questions (interview_id, question_text, question_type)
        VALUES (:interview_id, :question_text, :question_type)
        RETURNING id
        """,
        {
            "interview_id": interview_id,
            "question_text": question_text,
            "question_type": question_type,
        },
        fetch_one=True,
    )

    return row[0] if row else None


def insert_answer_db(interview_id: int, answer):
    execute_db(
        """
        INSERT INTO answers (interview_id, question_id, transcription, score, feedback)
        VALUES (:interview_id, :question_id, :transcription, :score, :feedback)
        """,
        {
            "interview_id": interview_id,
            "question_id": answer["question_id"],
            "transcription": answer["transcription"],
            "score": answer["score"],
            "feedback": answer["feedback"],
        },
    )


def get_db_question_texts(interview_id: int):
    rows = execute_db(
        "SELECT question_text FROM questions WHERE interview_id = :interview_id",
        {"interview_id": interview_id},
        fetch_all=True,
    )

    return [row[0] for row in rows] if rows else []


def create_interview_logic(data: InterviewCreate):
    global counter

    row = execute_db(
        """
        INSERT INTO interviews (candidate_name, position_title, status)
        VALUES (:candidate_name, :position_title, :status)
        RETURNING id
        """,
        {
            "candidate_name": data.candidate_name,
            "position_title": data.position_title,
            "status": "created",
        },
        fetch_one=True,
    )

    if row:
        interview_id = row[0]
        counter = max(counter, interview_id + 1)
    else:
        interview_id = counter
        counter += 1

    interviews_db[interview_id] = {
        "id": interview_id,
        "candidate_name": data.candidate_name,
        "position_title": data.position_title,
        "level": data.level,
        "status": "created",
        "question_count": 0,
        "max_questions": 5,
        "source": "web",
        "report_generated": False,
    }

    questions_db[interview_id] = []
    answers_db[interview_id] = []

    return {
        "message": "Entrevista creada correctamente",
        "interview_id": interview_id,
        "candidate_name": data.candidate_name,
        "position_title": data.position_title,
        "status": "created",
    }


@router.post("/")
def create_interview_root(data: InterviewCreate):
    return create_interview_logic(data)


@router.post("/create")
def create_interview_create(data: InterviewCreate):
    return create_interview_logic(data)


def get_question_categories(position_title: str, answered_count: int, max_questions: int):
    normalized_position = position_title.lower()

    if answered_count == 0:
        return ["experience"]

    if answered_count >= max_questions - 1:
        return ["problem_solving", "closing"]

    if any(word in normalized_position for word in ["postgresql", "sql", "base de datos", "database"]):
        return ["postgresql", "backend", "general"]

    if any(word in normalized_position for word in ["python", "fastapi", "api", "backend"]):
        return ["backend", "postgresql", "general"]

    return ["general", "backend", "problem_solving"]


def generate_question_from_context(interview_id: int):
    interview = interviews_db[interview_id]
    answered_count = interview["question_count"]
    categories = get_question_categories(
        interview["position_title"],
        answered_count,
        interview["max_questions"],
    )
    previous_texts = {
        question["question_text"]
        for question in questions_db.get(interview_id, [])
    }
    previous_texts.update(get_db_question_texts(interview_id))

    candidates = []
    for category in categories:
        candidates.extend(QUESTION_BANK.get(category, []))

    if not candidates:
        candidates = QUESTION_BANK["general"]

    formatted_candidates = [
        candidate.format(
            candidate_name=interview["candidate_name"],
            position_title=interview["position_title"],
        )
        for candidate in candidates
    ]
    available_questions = [
        candidate
        for candidate in formatted_candidates
        if candidate not in previous_texts
    ]

    if not available_questions:
        available_questions = formatted_candidates

    question_text = random.choice(available_questions)
    question_type = "experience" if answered_count == 0 else "technical"

    if answered_count >= interview["max_questions"] - 1:
        question_type = "problem_solving"

    question_db_id = insert_question_db(interview_id, question_text, question_type)
    fallback_question_id = len(questions_db.get(interview_id, [])) + 1
    question = {
        "question_id": question_db_id or fallback_question_id,
        "question_text": question_text,
        "question_type": question_type,
    }

    questions_db[interview_id].append(question)
    return question


@router.post("/start/{interview_id}")
def start_interview(interview_id: int):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    interview = interviews_db[interview_id]
    interview["status"] = "in_progress"
    update_interview_status_db(interview_id, "in_progress")

    if questions_db.get(interview_id):
        return {
            "message": "Entrevista ya iniciada",
            "interview_id": interview_id,
            "question": questions_db[interview_id][-1],
        }

    question = generate_question_from_context(interview_id)

    return {
        "message": "Entrevista iniciada correctamente",
        "interview_id": interview_id,
        "question": question,
    }


def evaluate_answer_text(transcription: str):
    answer_text = transcription.lower()

    score = 70
    feedback = "Respuesta aceptable. Puede mejorar agregando mas detalle tecnico."

    technical_words = [
        "sql",
        "postgresql",
        "base de datos",
        "tabla",
        "consulta",
        "llave primaria",
        "llave foranea",
        "primary key",
        "foreign key",
        "indice",
        "select",
        "insert",
        "update",
        "delete",
        "api",
        "endpoint",
        "fastapi",
        "python",
    ]

    matches = sum(1 for word in technical_words if word in answer_text)

    if matches >= 5:
        score = 95
        feedback = "Excelente respuesta tecnica. Muestra buen dominio de conceptos relacionados con el puesto."
    elif matches >= 4:
        score = 90
        feedback = "Buena respuesta tecnica. Muestra conocimiento del tema."
    elif matches >= 2:
        score = 80
        feedback = "Respuesta adecuada. Tiene base tecnica, aunque puede profundizar mas."
    elif len(answer_text.strip()) < 20:
        score = 50
        feedback = "Respuesta muy corta. Debe explicar mejor sus ideas."

    return score, feedback


def get_next_question_after_duplicate(interview_id: int, question_id: int):
    questions = questions_db.get(interview_id, [])

    for index, question in enumerate(questions):
        if question["question_id"] == question_id and index + 1 < len(questions):
            return questions[index + 1]

    return None


def answer_logic(interview_id: int, data: AnswerCreate):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    interview = interviews_db[interview_id]
    existing_answer = next(
        (
            answer
            for answer in answers_db.get(interview_id, [])
            if answer["question_id"] == data.question_id
        ),
        None,
    )

    if existing_answer:
        next_question = get_next_question_after_duplicate(interview_id, data.question_id)
        finished = interview.get("status") == "ready_to_finish" or next_question is None

        return {
            "message": "Respuesta ya registrada anteriormente",
            "answer": existing_answer,
            "finished": finished,
            "next_question": None if finished else next_question,
        }

    score, feedback = evaluate_answer_text(data.transcription)
    answer = {
        "question_id": data.question_id,
        "transcription": data.transcription,
        "score": score,
        "feedback": feedback,
    }

    answers_db[interview_id].append(answer)
    insert_answer_db(interview_id, answer)

    interview["question_count"] += 1

    if interview["question_count"] >= interview["max_questions"]:
        interview["status"] = "ready_to_finish"
        update_interview_status_db(interview_id, "ready_to_finish")

        return {
            "message": "Respuesta guardada. La entrevista puede finalizar.",
            "answer": answer,
            "finished": True,
            "next_question": None,
        }

    next_question = generate_question_from_context(interview_id)

    return {
        "message": "Respuesta guardada correctamente",
        "answer": answer,
        "finished": False,
        "next_question": next_question,
    }


@router.post("/answer/{interview_id}")
def answer_interview(interview_id: int, data: AnswerCreate):
    return answer_logic(interview_id, data)


@router.post("/{interview_id}/answer")
def answer_interview_alternative(interview_id: int, data: AnswerCreate):
    return answer_logic(interview_id, data)


@router.get("/{interview_id}")
def get_interview(interview_id: int):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    interview = interviews_db[interview_id]

    return {
        "interview": interviews_db[interview_id],
        "status": interview["status"],
        "interview_id": interview_id,
        "candidate_name": interview["candidate_name"],
        "position_title": interview["position_title"],
        "question_count": interview["question_count"],
        "total_answers": len(answers_db.get(interview_id, [])),
        "report_generated": interview.get("report_generated", False),
        "questions": questions_db.get(interview_id, []),
        "answers": answers_db.get(interview_id, []),
    }


@router.get("/")
def list_interviews():
    return {
        "interviews": list(interviews_db.values()),
    }
