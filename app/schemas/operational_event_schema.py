from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.action_result_schema import ActionResult
from app.schemas.ai_response_schema import AutomationAction


EventStatus = Literal["Analyzed", "In Progress", "Escalated", "Resolved"]


class PersistedOperationalEvent(BaseModel):
    """Complete local record for an operational event after processing."""

    event_id: str
    member_id: str
    department: str
    issue: str
    event_description: str
    summary: str
    business_impact: str
    priority: str
    analysis: str
    recommended_actions: list[str]
    owner_team: str
    escalation_required: bool
    escalation_reason: str
    category: str
    subcategory: str
    confidence_score: int
    automation_actions: list[AutomationAction]
    action_results: list[ActionResult]
    status: EventStatus
    created_at: datetime
