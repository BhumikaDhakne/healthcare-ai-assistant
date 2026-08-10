from datetime import datetime, timezone

from pydantic import BaseModel, Field


class AuditLog(BaseModel):
    event_id: str
    action: str
    status: str
    message: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    target_team: str | None = None


class AuditLogResponse(BaseModel):
    """Public API representation of a stored audit record."""

    event_id: str
    action: str
    status: str
    message: str
    timestamp: datetime | None = None
    target_team: str | None = None
