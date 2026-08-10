from pydantic import BaseModel


class AskRequest(BaseModel):
    question: str


class AskSource(BaseModel):
    document: str
    section: str
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    sources: list[AskSource]
