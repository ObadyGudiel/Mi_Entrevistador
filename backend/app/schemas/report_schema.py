from pydantic import BaseModel
from typing import List


class FinalReport(BaseModel):
    candidate_name: str
    position: str
    technical_score: int
    communication_score: int
    problem_solving_score: int
    strengths: List[str]
    weaknesses: List[str]
    recommendation: str
    summary: str
