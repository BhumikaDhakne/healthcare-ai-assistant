from pydantic import BaseModel

'''
This schema ensures that the AI returns a structured response
instead of free-form text.
'''

class AutomationAction(BaseModel):
    action: str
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