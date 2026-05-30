import json

import psycopg2
from fastapi import APIRouter, HTTPException
from psycopg2.extras import Json, RealDictCursor

from app.config import DATABASE_URL
from app.routes.interview_routes import answers_db, interviews_db, questions_db

router = APIRouter()

reports_db = {}


def get_connection():
    if not DATABASE_URL:
        return None

    database_url = DATABASE_URL.replace("postgresql+psycopg2://", "postgresql://", 1)

    return psycopg2.connect(database_url)


def unique_answers_by_question(answers: list):
    unique = {}

    for answer in answers:
        question_id = answer.get("question_id")
        if question_id not in unique:
            unique[question_id] = answer

    return list(unique.values())


def unique_questions_preferring_answered(questions: list, answers: list):
    answers_by_question = {
        answer.get("question_id"): answer
        for answer in answers
    }
    unique = {}

    for question in questions:
        key = question.get("question_text")
        previous = unique.get(key)

        if previous is None:
            unique[key] = question
            continue

        previous_has_answer = previous.get("question_id") in answers_by_question
        current_has_answer = question.get("question_id") in answers_by_question

        if current_has_answer and not previous_has_answer:
            unique[key] = question

    return list(unique.values())


def normalize_report_json(report_json):
    if isinstance(report_json, str):
        return json.loads(report_json)

    return report_json


def row_to_report_summary(row):
    return {
        "id": row["id"],
        "interview_id": row["interview_id"],
        "candidate_name": row.get("candidate_name"),
        "position_title": row.get("position_title"),
        "final_score": row["final_score"],
        "recommendation": row["recommendation"],
        "source": row.get("source"),
        "total_questions": row.get("total_questions", 0),
        "total_answers": row.get("total_answers", 0),
        "created_at": row["created_at"].isoformat() if row.get("created_at") else None,
    }


def report_exists_db(interview_id: int, source: str):
    connection = get_connection()

    if connection is None:
        return False

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT 1
                FROM reports
                WHERE interview_id = %s AND source = %s
                LIMIT 1
                """,
                (interview_id, source),
            )
            return cursor.fetchone() is not None
    except Exception as exc:
        print(f"[DB] Error verificando reporte: {exc}", flush=True)
        return False
    finally:
        connection.close()


def save_report_db(interview_id: int, report: dict):
    connection = get_connection()

    if connection is None:
        return

    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO reports (
                        interview_id,
                        candidate_name,
                        position_title,
                        final_score,
                        recommendation,
                        report_json,
                        source,
                        total_questions,
                        total_answers
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        interview_id,
                        report["candidate_name"],
                        report["position"],
                        report["technical_score"],
                        report["recommendation"],
                        Json(report),
                        report.get("source", "web"),
                        len(report.get("questions", [])),
                        len(report.get("answers", [])),
                    ),
                )
                cursor.execute(
                    "UPDATE interviews SET status = 'finished' WHERE id = %s",
                    (interview_id,),
                )
    except Exception as exc:
        print(f"[DB] Error guardando reporte: {exc}", flush=True)
    finally:
        connection.close()


def build_report(interview_id: int, source: str = "web"):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    interview = interviews_db[interview_id]
    answers = unique_answers_by_question(answers_db.get(interview_id, []))
    questions = unique_questions_preferring_answered(
        questions_db.get(interview_id, []),
        answers,
    )
    total_questions = len(questions)
    answered_question_ids = {
        answer.get("question_id")
        for answer in answers
    }
    questions = [
        question
        for question in questions
        if question.get("question_id") in answered_question_ids
    ]

    if answers:
        final_score = round(sum(answer["score"] for answer in answers) / len(answers))
    else:
        final_score = 0

    if final_score >= 85:
        recommendation = "Recomendado"
    elif final_score >= 70:
        recommendation = "Recomendado con observaciones"
    elif final_score >= 60:
        recommendation = "Requiere segunda entrevista"
    else:
        recommendation = "No recomendado"

    report = {
        "interview_id": interview_id,
        "candidate_name": interview["candidate_name"],
        "position": interview["position_title"],
        "position_title": interview["position_title"],
        "technical_score": final_score,
        "communication_score": max(final_score - 5, 0),
        "problem_solving_score": max(final_score - 3, 0),
        "recommendation": recommendation,
        "source": source,
        "total_questions": total_questions,
        "total_answers": len(answers),
        "strengths": [
            "Respondio las preguntas de la entrevista tecnica",
            "Mostro conocimiento relacionado con el puesto",
            "Demostro disposicion para explicar sus respuestas",
        ],
        "weaknesses": [
            "Debe reforzar respuestas con ejemplos practicos",
            "Debe profundizar en conceptos tecnicos avanzados",
            "Puede mejorar la claridad y estructura de sus explicaciones",
        ],
        "questions": questions,
        "answers": answers,
        "summary": (
            f"El candidato {interview['candidate_name']} fue evaluado para el puesto "
            f"{interview['position_title']} y obtuvo un puntaje tecnico de "
            f"{final_score} sobre 100."
        ),
    }

    reports_db[interview_id] = report
    return report


def generate_and_save_report(interview_id: int, source: str = "web"):
    if report_exists_db(interview_id, source):
        connection = get_connection()
        if connection is not None:
            try:
                with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(
                        """
                        SELECT report_json
                        FROM reports
                        WHERE interview_id = %s AND source = %s
                        ORDER BY created_at DESC, id DESC
                        LIMIT 1
                        """,
                        (interview_id, source),
                    )
                    row = cursor.fetchone()

                if row:
                    report = normalize_report_json(row["report_json"])
                    reports_db[interview_id] = report
                    return report
            finally:
                connection.close()

    report = build_report(interview_id, source=source)
    save_report_db(interview_id, report)

    if interview_id in interviews_db:
        interviews_db[interview_id]["status"] = "report_generated"
        interviews_db[interview_id]["report_generated"] = True

    return report


@router.post("/generate/{interview_id}")
def generate_report(interview_id: int):
    report = generate_and_save_report(interview_id, source="web")

    if interview_id in interviews_db:
        interviews_db[interview_id]["status"] = "report_generated"
        interviews_db[interview_id]["report_generated"] = True

    return {
        "message": "Reporte generado correctamente",
        "report": report,
    }


@router.get("/")
def list_reports():
    connection = get_connection()

    if connection is None:
        return {
            "reports": [
                {
                    "interview_id": interview_id,
                    "candidate_name": report["candidate_name"],
                    "position_title": report["position_title"],
                    "final_score": report["technical_score"],
                    "recommendation": report["recommendation"],
                    "source": report.get("source", "web"),
                    "total_questions": report.get("total_questions", 0),
                    "total_answers": report.get("total_answers", 0),
                    "created_at": None,
                }
                for interview_id, report in reports_db.items()
            ]
        }

    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    interview_id,
                    candidate_name,
                    position_title,
                    final_score,
                    recommendation,
                    source,
                    total_questions,
                    total_answers,
                    created_at
                FROM reports
                ORDER BY created_at DESC, id DESC
                """
            )
            rows = cursor.fetchall()

        return {
            "reports": [row_to_report_summary(row) for row in rows],
        }
    except Exception as exc:
        print(f"[DB] Error consultando reportes: {exc}", flush=True)
        raise HTTPException(status_code=500, detail="No se pudieron cargar los reportes")
    finally:
        connection.close()


@router.delete("/{report_id}")
def delete_report(report_id: int):
    connection = get_connection()

    if connection is None:
        removed = reports_db.pop(report_id, None)

        if removed is None:
            raise HTTPException(status_code=404, detail="Reporte no encontrado")

        return {
            "message": "Reporte eliminado correctamente",
            "report_id": report_id,
        }

    try:
        with connection:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    DELETE FROM reports
                    WHERE id = %s
                    RETURNING id, interview_id
                    """,
                    (report_id,),
                )
                row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Reporte no encontrado")

        reports_db.pop(row["interview_id"], None)

        return {
            "message": "Reporte eliminado correctamente",
            "report_id": row["id"],
        }
    except HTTPException:
        raise
    except Exception as exc:
        print(f"[DB] Error eliminando reporte: {exc}", flush=True)
        raise HTTPException(status_code=500, detail="No se pudo eliminar el reporte")
    finally:
        connection.close()


@router.get("/{interview_id}")
def get_report(interview_id: int):
    connection = get_connection()

    if connection is not None:
        try:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT report_json
                    FROM reports
                    WHERE interview_id = %s
                    ORDER BY created_at DESC, id DESC
                    LIMIT 1
                    """,
                    (interview_id,),
                )
                row = cursor.fetchone()

            if row:
                return {
                    "report": normalize_report_json(row["report_json"]),
                }
        except Exception as exc:
            print(f"[DB] Error consultando reporte: {exc}", flush=True)
        finally:
            connection.close()

    if interview_id not in reports_db:
        report = build_report(interview_id)
    else:
        report = reports_db[interview_id]

    return {
        "report": report,
    }
