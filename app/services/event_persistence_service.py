from datetime import datetime, timezone

from app.repositories.event_repository import EventRepository
from app.schemas.action_result_schema import ActionResult
from app.schemas.ai_response_schema import AIResponse
from app.schemas.event_schema import EventRequest
from app.schemas.operational_event_schema import PersistedOperationalEvent


class EventPersistenceService:
    """Builds and stores the durable record produced by event processing."""

    def __init__(self, repository: EventRepository | None = None):
        self.repository = repository or EventRepository()

    def persist_processed_event(
        self,
        event: EventRequest,
        ai_response: AIResponse,
        action_results: list[ActionResult],
    ) -> PersistedOperationalEvent:
        persisted_event = PersistedOperationalEvent(
            event_id=event.event_id,
            member_id=event.member_id,
            department=event.department,
            issue=event.issue,
            event_description=event.event_description,
            summary=ai_response.summary,
            business_impact=ai_response.business_impact,
            priority=ai_response.priority,
            analysis=ai_response.analysis,
            recommended_actions=ai_response.recommended_actions,
            owner_team=ai_response.owner_team,
            escalation_required=ai_response.escalation_required,
            escalation_reason=ai_response.escalation_reason,
            category=ai_response.category,
            subcategory=ai_response.subcategory,
            confidence_score=ai_response.confidence_score,
            automation_actions=ai_response.automation_actions,
            action_results=action_results,
            status=self._derive_status(action_results),
            created_at=datetime.now(timezone.utc),
        )
        return self.repository.save(persisted_event)

    def get_all_events(self) -> list[PersistedOperationalEvent]:
        return self.repository.get_all()

    @staticmethod
    def _derive_status(action_results: list[ActionResult]) -> str:
        successful_actions = {
            result.action
            for result in action_results
            if result.status.upper() in {"SUCCESS", "COMPLETED"}
        }

        if "ESCALATE_CASE" in successful_actions:
            return "Escalated"
        if successful_actions:
            return "In Progress"
        return "Analyzed"
