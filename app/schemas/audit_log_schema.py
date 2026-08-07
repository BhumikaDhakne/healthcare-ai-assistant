from pydantic import BaseModel


class AuditLog(BaseModel):
    event_id: str
    action: str
    status: str
    message: str