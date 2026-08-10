from datetime import datetime

from pydantic import BaseModel


class KnowledgeSectionResponse(BaseModel):
    identifier: str
    title: str
    content: str


class KnowledgeDocumentResponse(BaseModel):
    """Catalog representation of an operational SOP source document."""

    name: str
    department: str | None = None
    category: str | None = None
    document_type: str | None = None
    section_count: int
    last_updated: datetime | None = None
    description: str | None = None
    sections: list[str]
    section_details: list[KnowledgeSectionResponse]
