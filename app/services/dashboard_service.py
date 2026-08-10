from collections import Counter
from datetime import timezone

from app.exceptions import (
    AuditPersistenceError,
    DashboardDataError,
    EventPersistenceError,
)
from app.repositories.audit_repository import AuditRepository
from app.repositories.event_repository import EventRepository
from app.schemas.dashboard_schema import DashboardEvent, DashboardResponse


class DashboardService:
    """Calculates dashboard metrics from persisted event and audit data."""

    def __init__(
        self,
        event_repository: EventRepository | None = None,
        audit_repository: AuditRepository | None = None,
    ):
        self.event_repository = event_repository or EventRepository()
        self.audit_repository = audit_repository or AuditRepository()

    def get_dashboard(self) -> DashboardResponse:
        try:
            events = self.event_repository.get_all()
            audit_logs = self.audit_repository.get_all()
        except (EventPersistenceError, AuditPersistenceError) as error:
            raise DashboardDataError("Persisted dashboard data could not be read.") from error

        action_results = [
            result
            for event in events
            for result in event.action_results
        ]
        successful_actions = sum(
            result.status.upper() in {"SUCCESS", "COMPLETED"}
            for result in action_results
        )
        failed_actions = sum(
            result.status.upper() in {"FAILED", "ERROR"}
            for result in action_results
        )

        status_counts = Counter(event.status for event in events)
        escalated_events = sum(
            event.status == "Escalated" or event.escalation_required
            for event in events
        )
        recent_events = [
            self._to_dashboard_event(event)
            for event in sorted(events, key=self._created_at_key, reverse=True)
        ]

        return DashboardResponse(
            total_events=len(events),
            high_priority_events=sum(event.priority == "High" for event in events),
            critical_events=sum(event.priority == "Critical" for event in events),
            in_progress_events=status_counts["In Progress"],
            escalated_events=escalated_events,
            analyzed_events=status_counts["Analyzed"],
            resolved_events=status_counts["Resolved"],
            open_issues=sum(event.status != "Resolved" for event in events),
            automation_actions=len(action_results),
            successful_actions=successful_actions,
            failed_actions=failed_actions,
            audit_log_entries=len(audit_logs),
            events_by_department=dict(Counter(event.department for event in events)),
            events_by_category=dict(Counter(event.category for event in events)),
            recent_events=recent_events,
            escalated_cases=escalated_events,
            recent_incidents=recent_events,
        )

    @staticmethod
    def _to_dashboard_event(event) -> DashboardEvent:
        return DashboardEvent(
            event_id=event.event_id,
            issue=event.issue,
            department=event.department,
            priority=event.priority,
            owner_team=event.owner_team,
            category=event.category,
            status=event.status,
            escalation_required=event.escalation_required,
            created_at=event.created_at,
        )

    @staticmethod
    def _created_at_key(event):
        if event.created_at.tzinfo is None:
            return event.created_at.replace(tzinfo=timezone.utc)
        return event.created_at
