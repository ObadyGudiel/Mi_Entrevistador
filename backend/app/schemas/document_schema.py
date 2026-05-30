from pydantic import BaseModel


class DocumentResponse(BaseModel):
    interview_id: int
    document_type: str
    file_name: str
    status: str
