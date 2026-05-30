from pydantic import BaseModel


class AnswerCreate(BaseModel):
    interview_id: int
    question_id: int
    transcription: str
