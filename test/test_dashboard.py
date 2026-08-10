import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.repositories.audit_repository import AuditRepository
from app.repositories.event_repository import EventRepository
from app.schemas.action_result_schema import ActionResult
from app.schemas.ai_response_schema import AutomationAction
from app.schemas.audit_log_schema import AuditLog
from app.schemas.dashboard_schema import DashboardResponse
from app.schemas.operational_event_schema import PersistedOperationalEvent
from app.services.dashboard_service import DashboardService


def build_event(
    event_id,
    priority,
    status,
    created_at,
    action_results,
    escalation_required=False,
    department="Diagnostics",
    category="Diagnostics",
):
    return PersistedOperationalEvent(
        event_id=event_id,
        member_id=f"MEM-{event_id}",
        department=department,
        issue=f"Issue {event_id}",
        event_description="Test operational event.",
        summary="Test summary.",
        business_impact="Test impact.",
        priority=priority,
        analysis="Test analysis.",
        recommended_actions=[],
        owner_team="Diagnostics Operations",
        escalation_required=escalation_required,
        escalation_reason="Test reason.",
        category=category,
        subcategory="Test subcategory.",
        confidence_score=90,
        automation_actions=[
            AutomationAction(
                action=result.action,
                target_team="Diagnostics Operations",
                message="Test action.",
            )
            for result in action_results
        ],
        action_results=action_results,
        status=status,
        created_at=created_at,
    )


class DashboardApiTests(unittest.TestCase):
    def _service_with_events(self, temp_dir):
        event_repository = EventRepository(Path(temp_dir) / "operational_events.json")
        audit_repository = AuditRepository(Path(temp_dir) / "audit_logs.json")
        events = [
            build_event(
                "EVT-1", "High", "In Progress",
                datetime(2026, 1, 1, tzinfo=timezone.utc),
                [ActionResult(action="NOTIFY_OWNER_TEAM", status="SUCCESS", message="Sent")],
            ),
            build_event(
                "EVT-2", "Critical", "Escalated",
                datetime(2026, 1, 3, tzinfo=timezone.utc),
                [ActionResult(action="ESCALATE_CASE", status="SUCCESS", message="Escalated")],
                escalation_required=True,
                department="Claims",
                category="Claims Management",
            ),
            build_event(
                "EVT-3", "Low", "Analyzed",
                datetime(2026, 1, 2, tzinfo=timezone.utc),
                [],
            ),
            build_event(
                "EVT-4", "Medium", "Resolved",
                datetime(2026, 1, 4, tzinfo=timezone.utc),
                [ActionResult(action="CREATE_TICKET", status="FAILED", message="Failed")],
            ),
        ]
        for event in events:
            event_repository.save(event)

        audit_repository.append(
            AuditLog(event_id="EVT-1", action="NOTIFY_OWNER_TEAM", status="SUCCESS", message="Sent")
        )
        audit_repository.append(
            AuditLog(event_id="EVT-2", action="ESCALATE_CASE", status="SUCCESS", message="Escalated")
        )
        return DashboardService(event_repository, audit_repository)

    def test_dashboard_derives_metrics_and_orders_recent_events(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            dashboard = self._service_with_events(temp_dir).get_dashboard()

        self.assertEqual(dashboard.total_events, 4)
        self.assertEqual(dashboard.high_priority_events, 1)
        self.assertEqual(dashboard.critical_events, 1)
        self.assertEqual(dashboard.in_progress_events, 1)
        self.assertEqual(dashboard.escalated_events, 1)
        self.assertEqual(dashboard.analyzed_events, 1)
        self.assertEqual(dashboard.resolved_events, 1)
        self.assertEqual(dashboard.open_issues, 3)
        self.assertEqual(dashboard.automation_actions, 3)
        self.assertEqual(dashboard.successful_actions, 2)
        self.assertEqual(dashboard.failed_actions, 1)
        self.assertEqual(dashboard.audit_log_entries, 2)
        self.assertEqual(dashboard.events_by_department, {"Diagnostics": 3, "Claims": 1})
        self.assertEqual([event.event_id for event in dashboard.recent_events], ["EVT-4", "EVT-2", "EVT-3", "EVT-1"])
        self.assertEqual(dashboard.recent_incidents, dashboard.recent_events)
        self.assertEqual(dashboard.escalated_cases, dashboard.escalated_events)

    def test_empty_or_missing_storage_returns_zero_metrics(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            dashboard = DashboardService(
                EventRepository(Path(temp_dir) / "missing_events.json"),
                AuditRepository(Path(temp_dir) / "missing_audits.json"),
            ).get_dashboard()

        self.assertEqual(dashboard.total_events, 0)
        self.assertEqual(dashboard.automation_actions, 0)
        self.assertEqual(dashboard.recent_events, [])

    def test_endpoint_returns_validated_response_model(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            service = self._service_with_events(temp_dir)
            with patch.object(main, "dashboard_service", service):
                response = TestClient(main.app).get("/dashboard")

        self.assertEqual(response.status_code, 200)
        dashboard = DashboardResponse.model_validate(response.json())
        self.assertEqual(dashboard.total_events, 4)
        self.assertEqual(dashboard.recent_events[0].event_id, "EVT-4")

    def test_invalid_event_storage_returns_controlled_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            event_path = Path(temp_dir) / "operational_events.json"
            event_path.write_text(json.dumps([{"event_id": "incomplete"}]), encoding="utf-8")
            service = DashboardService(EventRepository(event_path), AuditRepository(Path(temp_dir) / "audit_logs.json"))
            with patch.object(main, "dashboard_service", service):
                response = TestClient(main.app).get("/dashboard")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"], "Dashboard data could not be retrieved.")


if __name__ == "__main__":
    unittest.main()
