import os

from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from dotenv import load_dotenv
from twilio.rest import Client
from twilio.twiml.voice_response import Gather, VoiceResponse

from app.routes.interview_routes import (
    AnswerCreate,
    answer_logic,
    interviews_db,
    questions_db,
    start_interview,
    update_interview_status_db,
)
from app.routes.report_routes import generate_and_save_report

load_dotenv()

router = APIRouter()

TWILIO_LANGUAGE = "es-MX"


class TwilioCallRequest(BaseModel):
    phone_number: str


def get_public_base_url() -> str:
    public_base_url = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")

    if not public_base_url:
        raise HTTPException(
            status_code=500,
            detail="PUBLIC_BASE_URL no esta configurada para recibir webhooks de Twilio",
        )

    return public_base_url


def get_twilio_client() -> Client:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")

    if not account_sid or not auth_token:
        raise HTTPException(
            status_code=500,
            detail="Credenciales de Twilio no configuradas",
        )

    return Client(account_sid, auth_token)


def get_twilio_phone_number() -> str:
    phone_number = os.getenv("TWILIO_PHONE_NUMBER", "")

    if not phone_number:
        raise HTTPException(
            status_code=500,
            detail="TWILIO_PHONE_NUMBER no esta configurado",
        )

    return phone_number


def build_webhook_url(path: str) -> str:
    if not path.startswith("/"):
        path = f"/{path}"

    return f"{get_public_base_url()}{path}"


def log_twilio(message: str):
    print(f"[Twilio] {message}", flush=True)


def get_question(interview_id: int, question_index: int):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    if question_index < 1:
        raise HTTPException(status_code=400, detail="Indice de pregunta invalido")

    if not questions_db.get(interview_id):
        start_interview(interview_id)

    questions = questions_db.get(interview_id, [])

    if question_index > len(questions):
        raise HTTPException(status_code=404, detail="Pregunta no encontrada")

    return questions[question_index - 1]


def build_question_twiml(interview_id: int, question_index: int) -> str:
    question = get_question(interview_id, question_index)
    answer_url = build_webhook_url(f"/twilio/answer/{interview_id}/{question_index}")
    repeat_url = build_webhook_url(f"/twilio/voice/{interview_id}/{question_index}")
    total_questions = interviews_db.get(interview_id, {}).get("max_questions", 5)

    log_twilio(
        f"Preparando pregunta question_id={question['question_id']} "
        f"action={answer_url}"
    )

    response = VoiceResponse()
    if question_index == 1:
        response.pause(length=1)
        response.say(
            f"Inicio de la entrevista, pregunta {question_index} de {total_questions}.",
            language=TWILIO_LANGUAGE,
        )
        response.pause(length=1)
    response.say(
        question["question_text"],
        language=TWILIO_LANGUAGE,
    )

    gather = Gather(
        input="speech",
        language=TWILIO_LANGUAGE,
        timeout=15,
        speech_timeout="5",
        max_speech_time=90,
        action=answer_url,
        method="POST",
    )
    gather.say(
        "Puedes responder ahora.",
        language=TWILIO_LANGUAGE,
    )

    response.append(gather)
    response.say(
        "No recibi una respuesta. Repetire la pregunta.",
        language=TWILIO_LANGUAGE,
    )
    response.redirect(
        repeat_url,
        method="POST",
    )

    return str(response)


def build_initial_test_twiml(interview_id: int) -> str:
    next_url = build_webhook_url(f"/twilio/voice/{interview_id}/1")

    response = VoiceResponse()
    response.say("Hola. Esta es una prueba de voz.", language=TWILIO_LANGUAGE)
    response.pause(length=1)
    response.redirect(next_url, method="POST")

    return str(response)


@router.post("/call/{interview_id}")
def call_candidate(interview_id: int, data: TwilioCallRequest):
    if interview_id not in interviews_db:
        raise HTTPException(status_code=404, detail="Entrevista no encontrada")

    if not data.phone_number.strip():
        raise HTTPException(status_code=400, detail="Numero de telefono requerido")

    client = get_twilio_client()
    from_number = get_twilio_phone_number()
    voice_url = build_webhook_url(f"/twilio/voice/{interview_id}/1")
    status_url = build_webhook_url(f"/twilio/status/{interview_id}")

    log_twilio(f"TWILIO CALL WEBHOOK URL: {voice_url}")
    log_twilio(f"TWILIO STATUS CALLBACK URL: {status_url}")
    log_twilio(f"Iniciando llamada interview_id={interview_id} to={data.phone_number}")

    try:
        call = client.calls.create(
            to=data.phone_number,
            from_=from_number,
            url=voice_url,
            method="POST",
            status_callback=status_url,
            status_callback_method="POST",
            status_callback_event=["initiated", "ringing", "answered", "completed"],
        )
    except Exception as exc:
        log_twilio(f"Error iniciando llamada interview_id={interview_id}: {exc}")
        raise HTTPException(
            status_code=502,
            detail=f"No se pudo iniciar la llamada con Twilio: {exc}",
        ) from exc

    log_twilio(f"Llamada creada call_sid={call.sid} interview_id={interview_id}")

    return {
        "message": "Llamada iniciada correctamente",
        "call_sid": call.sid,
        "interview_id": interview_id,
        "to": data.phone_number,
    }


@router.post("/test-voice")
def test_voice():
    log_twilio("TWILIO TEST VOICE WEBHOOK")

    response = VoiceResponse()
    response.say("Hola. Esta es una prueba de voz.", language=TWILIO_LANGUAGE)
    response.pause(length=1)
    response.say("Si escuchas esto, Twilio esta reproduciendo TwiML.", language=TWILIO_LANGUAGE)

    return Response(content=str(response), media_type="text/xml")


@router.post("/status/{interview_id}")
def call_status(
    interview_id: int,
    CallSid: str = Form(default=""),
    CallStatus: str = Form(default=""),
    CallDuration: str = Form(default=""),
    ErrorCode: str = Form(default=""),
    ErrorMessage: str = Form(default=""),
):
    log_twilio(
        "TWILIO CALL STATUS: "
        f"interview_id={interview_id}, "
        f"CallSid={CallSid}, "
        f"CallStatus={CallStatus}, "
        f"CallDuration={CallDuration}, "
        f"ErrorCode={ErrorCode}, "
        f"ErrorMessage={ErrorMessage}"
    )

    return {"ok": True}


@router.post("/voice/{interview_id}/{question_index}")
def voice_question(interview_id: int, question_index: int):
    log_twilio(
        f"TWILIO VOICE WEBHOOK: interview_id={interview_id}, "
        f"question_index={question_index}"
    )

    return Response(
        content=build_question_twiml(interview_id, question_index),
        media_type="text/xml",
    )


@router.post("/answer/{interview_id}/{question_index}")
def receive_voice_answer(
    interview_id: int,
    question_index: int,
    SpeechResult: str = Form(default=""),
):
    log_twilio(
        f"TWILIO ANSWER WEBHOOK: interview_id={interview_id}, "
        f"question_index={question_index}"
    )

    question = get_question(interview_id, question_index)
    transcription = SpeechResult.strip()
    log_twilio(f"SpeechResult recibido: {transcription}")

    response = VoiceResponse()

    if not transcription:
        retry_url = build_webhook_url(f"/twilio/voice/{interview_id}/{question_index}")
        log_twilio(
            f"Respuesta vacia interview_id={interview_id} "
            f"question_index={question_index}; retry={retry_url}"
        )
        response.say(
            "No pude escuchar tu respuesta. Intentemos de nuevo.",
            language=TWILIO_LANGUAGE,
        )
        response.redirect(
            retry_url,
            method="POST",
        )
        return Response(content=str(response), media_type="text/xml")

    log_twilio(
        f"Respuesta capturada interview_id={interview_id} "
        f"question_id={question['question_id']} transcription={transcription}"
    )
    interviews_db[interview_id]["source"] = "twilio"

    result = answer_logic(
        interview_id,
        AnswerCreate(
            question_id=question["question_id"],
            transcription=transcription,
        ),
    )

    if result["finished"]:
        log_twilio(f"Entrevista telefonica finalizada interview_id={interview_id}")
        interviews_db[interview_id]["status"] = "finished"
        update_interview_status_db(interview_id, "finished")
        report = generate_and_save_report(interview_id, source="twilio")
        interviews_db[interview_id]["status"] = "report_generated"
        interviews_db[interview_id]["report_generated"] = True
        update_interview_status_db(interview_id, "report_generated")
        log_twilio(
            f"Reporte Twilio generado interview_id={interview_id} "
            f"score={report.get('technical_score')}"
        )
        response.say(
            "Gracias por sus respuestas. Informe generado.",
            language=TWILIO_LANGUAGE,
        )
        response.hangup()
    else:
        next_index = len(questions_db.get(interview_id, []))
        next_url = build_webhook_url(f"/twilio/voice/{interview_id}/{next_index}")
        total_questions = interviews_db.get(interview_id, {}).get("max_questions", 5)

        log_twilio(
            f"Respuesta guardada interview_id={interview_id}; "
            f"siguiente_pregunta={next_index} redirect={next_url}"
        )
        response.say(
            f"Respuesta guardada, pregunta {next_index} de {total_questions}.",
            language=TWILIO_LANGUAGE,
        )
        response.redirect(
            next_url,
            method="POST",
        )

    return Response(content=str(response), media_type="text/xml")
