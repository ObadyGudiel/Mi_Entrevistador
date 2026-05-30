from typing import TypedDict, List, Dict, Any


class InterviewState(TypedDict):
    interview_id: int
    candidate_name: str
    position_title: str
    cv_summary: str
    job_summary: str
    current_question: str
    answers: List[Dict[str, Any]]
    question_count: int
    max_questions: int
    final_report: Dict[str, Any]
    status: str
