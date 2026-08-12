import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.repositories.event_repository import EventRepository
from app.schemas.action_result_schema import ActionResult
from app.schemas.ai_response_schema import AIResponse, AutomationAction
from app.services.event_persistence_service import EventPersistenceService


class FakeAIService:
    def analyze_event(self, event):
        return AIResponse(
            summary="A test operational event was analyzed.",
            business_impact="Test impact.",
            priority="High",
            analysis="Test analysis.",
            recommended_actions=["Investigate the event."],
            owner_team="Diagnostics Operations",
            escalation_required=False,
            escalation_reason="No escalation action was required.",
            category="Diagnostics",
            subcategory="Report Delay",
            confidence_score=90,
            automation_actions=[
                AutomationAction(
                    action="NOTIFY_OWNER_TEAM",
                    target_team="Diagnostics Operations",
                    message="Test notification.",
                )
            ],
        )


class FakeActionEngine:
    def execute_actions(self, event_id, response):
        return [
            ActionResult(
                action="NOTIFY_OWNER_TEAM",
                status="SUCCESS",
                message="Notification sent successfully.",
            )
        ]


class FailingActionEngine:
    def execute_actions(self, event_id, response):
        return [
            ActionResult(
                action="CREATE_TICKET",
                status="FAILED",
                message="Action execution failed: executor unavailable.",
            )
        ]


class EventPersistenceApiTests(unittest.TestCase):
    def test_post_persists_complete_event_and_get_returns_it(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "operational_events.json"
            persistence_service = EventPersistenceService(
                EventRepository(storage_path)
            )

            with (
                patch.object(main, "ai_service", FakeAIService()),
                patch.object(main, "action_engine", FakeActionEngine()),
                patch.object(main, "event_persistence_service", persistence_service),
            ):
                client = TestClient(main.app)
                post_response = client.post(
                    "/operational-events",
                    json={
                        "event_id": "TEST-EVENT-001",
                        "member_id": "TEST-MEMBER-001",
                        "department": "Diagnostics",
                        "issue": "Report delay",
                        "event_description": "Test event description.",
                    },
                )
                get_response = client.get("/operational-events")

            self.assertEqual(post_response.status_code, 200)
            self.assertTrue(storage_path.exists())
            self.assertEqual(get_response.status_code, 200)

            persisted_event = get_response.json()[0]
            self.assertEqual(persisted_event["event_id"], "TEST-EVENT-001")
            self.assertEqual(persisted_event["summary"], post_response.json()["ai_response"]["summary"])
            self.assertEqual(persisted_event["action_results"], post_response.json()["action_results"])
            self.assertEqual(persisted_event["status"], "In Progress")
            self.assertIn("created_at", persisted_event)

    def test_post_persists_event_when_all_actions_fail(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "operational_events.json"
            persistence_service = EventPersistenceService(EventRepository(storage_path))

            with (
                patch.object(main, "ai_service", FakeAIService()),
                patch.object(main, "action_engine", FailingActionEngine()),
                patch.object(main, "event_persistence_service", persistence_service),
            ):
                response = TestClient(main.app).post(
                    "/operational-events",
                    json={
                        "event_id": "TEST-EVENT-FAILED-001",
                        "member_id": "TEST-MEMBER-001",
                        "department": "Diagnostics",
                        "issue": "Report delay",
                        "event_description": "Test event description.",
                    },
                )
                persisted_event = persistence_service.get_all_events()[0]

            self.assertEqual(response.status_code, 200)
            self.assertEqual(persisted_event.action_results[0].status, "FAILED")
            self.assertEqual(persisted_event.status, "Analyzed")


if __name__ == "__main__":
    unittest.main()
