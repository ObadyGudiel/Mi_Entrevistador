from app.graph.state import InterviewState
from app.services.llm_service import generate_question, evaluate_answer
from app.services.report_service import generate_final_report


def analyze_cv(state: InterviewState) -> InterviewState:
    state["cv_summary"] = "Resumen del CV pendiente de generar con RAG/LLM."
    return state


def analyze_job_description(state: InterviewState) -> InterviewState:
    state["job_summary"] = "Resumen del puesto pendiente de generar con RAG/LLM."
    return state


def generate_interview_question(state: InterviewState) -> InterviewState:
    state["current_question"] = generate_question(
        state.get("cv_summary", ""),
        state.get("job_summary", ""),
        state.get("answers", []),
    )
    return state


def evaluate_candidate_answer(state: InterviewState) -> InterviewState:
    answers = state.get("answers", [])
    if answers:
        last = answers[-1]
        result = evaluate_answer(state.get("current_question", ""), last.get("transcription", ""))
        last.update(result)
    return state


def generate_report_node(state: InterviewState) -> InterviewState:
    state["final_report"] = generate_final_report(
        state.get("candidate_name", ""),
        state.get("position_title", ""),
        state.get("answers", []),
    )
    state["status"] = "completed"
    return state
