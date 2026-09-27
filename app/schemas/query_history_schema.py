from datetime import datetime, timezone

from pydantic import BaseModel, Field

from app.schemas.ask_schema import AskSource


class QueryHistoryRecord(BaseModel):
    question: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    sources: list[AskSource]
    searched_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )