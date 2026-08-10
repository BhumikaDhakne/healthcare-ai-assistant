from datetime import datetime

from pydantic import BaseModel


class DashboardEvent(BaseModel):
    event_id: str
    issue: str
    department: str
    priority: str
    owner_team: str
    category: str
    status: str
    escalation_required: bool
    created_at: datetime


class DashboardResponse(BaseModel):
    total_events: int
    high_priority_events: int
    critical_events: int
    in_progress_events: int
    escalated_events: int
    analyzed_events: int
    resolved_events: int
    open_issues: int
    automation_actions: int
    successful_actions: int
    failed_actions: int
    audit_log_entries: int
    events_by_department: dict[str, int]
    events_by_category: dict[str, int]
    recent_events: list[DashboardEvent]

    # Current frontend contract names for the same derived data.
    escalated_cases: int
    recent_incidents: list[DashboardEvent]
