from pydantic import BaseModel


class InterviewCreate(BaseModel):
    candidate_name: str
    position_title: str
    level: str = "Junior"
