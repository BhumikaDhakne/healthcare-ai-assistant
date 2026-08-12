from typing import Literal

from pydantic import BaseModel

'''
This schema ensures that the AI returns a structured response
instead of free-form text.
'''

class AutomationAction(BaseModel):
    action: Literal[
        "CREATE_INCIDENT",
        "CREATE_TICKET",
        "NOTIFY_OWNER_TEAM",
        "SEND_EMAIL",
        "ESCALATE_CASE",
    ]
    target_team: str | None = None
    message: str | None = None


class AIResponse(BaseModel):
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
