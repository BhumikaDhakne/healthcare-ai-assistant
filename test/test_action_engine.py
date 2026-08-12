import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

from app.actions.action_engine import ActionEngine
from app.actions.action_registry import ACTION_REGISTRY
from app.actions.base_action import BaseAction
from app.prompts.system_prompt import SYSTEM_PROMPT
from app.repositories.audit_repository import AuditRepository
from app.schemas.action_result_schema import ActionResult
from app.schemas.ai_response_schema import AIResponse, AutomationAction
from app.services.audit_service import AuditService
from app.services.event_persistence_service import EventPersistenceService


def response_with(actions):
    return AIResponse(
        summary="Test summary.",
        business_impact="Test impact.",
        priority="High",
        analysis="Test analysis.",
        recommended_actions=[],
        owner_team="Diagnostics Operations",
        escalation_required=False,
        escalation_reason="Test reason.",
        category="Diagnostics",
        subcategory="Report Delay",
        confidence_score=90,
        automation_actions=actions,
    )


class RaisingAction(BaseAction):
    def execute(self, action):
        raise RuntimeError("executor unavailable")


class ActionEngineTests(unittest.TestCase):
    def test_prompt_actions_match_action_registry(self):
        supported_section = SYSTEM_PROMPT.split("Supported automation actions:", 1)[1].split(
            "Do not generate any automation action outside this list.", 1
        )[0]
        prompt_actions = set(re.findall(r"- ([A-Z_]+)", supported_section))

        self.assertEqual(prompt_actions, set(ACTION_REGISTRY))

    def test_every_registered_action_returns_a_result(self):
        actions = [
            AutomationAction(
                action=name,
                target_team="Diagnostics Operations",
                message="Test action.",
            )
            for name in ACTION_REGISTRY
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_service = AuditService(AuditRepository(Path(temp_dir) / "audit.json"))
            with patch("app.services.email_service.EmailService.send_email", return_value=True):
                results = ActionEngine(audit_service).execute_actions("EVT-1", response_with(actions))

        self.assertEqual({result.action for result in results}, {action.action for action in actions})
        self.assertTrue(all(result.status == "SUCCESS" for result in results))

    def test_unsupported_action_is_failed_and_audited(self):
        unsupported = type("Action", (), {
            "action": "UNSUPPORTED_ACTION",
            "target_team": "Diagnostics Operations",
            "message": "Test action.",
        })()
        response = type("Response", (), {"automation_actions": [unsupported]})()
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_service = AuditService(AuditRepository(Path(temp_dir) / "audit.json"))
            results = ActionEngine(audit_service).execute_actions("EVT-2", response)
            logs = audit_service.get_all_logs()

        self.assertEqual(results[0].status, "FAILED")
        self.assertIn("Unsupported action", results[0].message)
        self.assertEqual(logs[0].action, "UNSUPPORTED_ACTION")
        self.assertEqual(logs[0].status, "FAILED")

    def test_executor_exception_is_failed_audited_and_other_actions_continue(self):
        original_executor = ACTION_REGISTRY["CREATE_TICKET"]
        ACTION_REGISTRY["CREATE_TICKET"] = RaisingAction()
        try:
            actions = [
                AutomationAction(action="CREATE_TICKET", target_team="Diagnostics Operations", message="Fail."),
                AutomationAction(action="NOTIFY_OWNER_TEAM", target_team="Diagnostics Operations", message="Continue."),
            ]
            with tempfile.TemporaryDirectory() as temp_dir:
                audit_service = AuditService(AuditRepository(Path(temp_dir) / "audit.json"))
                results = ActionEngine(audit_service).execute_actions("EVT-3", response_with(actions))
                logs = audit_service.get_all_logs()
        finally:
            ACTION_REGISTRY["CREATE_TICKET"] = original_executor

        self.assertEqual([result.status for result in results], ["FAILED", "SUCCESS"])
        self.assertEqual([log.status for log in logs], ["FAILED", "SUCCESS"])

    def test_invalid_ai_action_name_is_rejected(self):
        with self.assertRaises(ValidationError):
            AutomationAction(action="UPDATE_CASE")

    def test_all_failed_actions_leave_event_analyzed(self):
        status = EventPersistenceService._derive_status([
            ActionResult(action="CREATE_TICKET", status="FAILED", message="Failed."),
        ])
        self.assertEqual(status, "Analyzed")


if __name__ == "__main__":
    unittest.main()
