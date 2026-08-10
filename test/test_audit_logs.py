import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.repositories.audit_repository import AuditRepository
from app.schemas.action_result_schema import ActionResult
from app.services.audit_service import AuditService


class AuditLogApiTests(unittest.TestCase):
    def _client_with_storage(self, storage_path: Path):
        service = AuditService(AuditRepository(storage_path))
        return patch.object(main, "audit_service", service), TestClient(main.app)

    def test_get_returns_historical_records_without_missing_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "audit_logs.json"
            storage_path.write_text(
                json.dumps([
                    {
                        "event_id": "EVT-HISTORICAL-001",
                        "action": "CREATE_TICKET",
                        "status": "SUCCESS",
                        "message": "Ticket created successfully.",
                    }
                ]),
                encoding="utf-8",
            )

            service_patch, client = self._client_with_storage(storage_path)
            with service_patch:
                response = client.get("/audit-logs")

            self.assertEqual(response.status_code, 200)
            record = response.json()[0]
            self.assertEqual(record["event_id"], "EVT-HISTORICAL-001")
            self.assertIsNone(record["timestamp"])
            self.assertIsNone(record["target_team"])

    def test_get_returns_empty_list_for_missing_storage_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "missing_audit_logs.json"
            service_patch, client = self._client_with_storage(storage_path)
            with service_patch:
                response = client.get("/audit-logs")

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), [])

    def test_new_audit_record_has_utc_timestamp_and_target_team(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "audit_logs.json"
            service = AuditService(AuditRepository(storage_path))
            created = service.log_action(
                "EVT-NEW-001",
                ActionResult(
                    action="NOTIFY_OWNER_TEAM",
                    status="SUCCESS",
                    message="Notification sent successfully.",
                ),
                target_team="Diagnostics Operations",
            )

            self.assertIsNotNone(created.timestamp)
            self.assertEqual(created.timestamp.utcoffset().total_seconds(), 0)

            with patch.object(main, "audit_service", service):
                response = TestClient(main.app).get("/audit-logs")

            self.assertEqual(response.status_code, 200)
            record = response.json()[0]
            self.assertEqual(record["target_team"], "Diagnostics Operations")
            self.assertIsNotNone(record["timestamp"])

    def test_invalid_stored_record_returns_controlled_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_path = Path(temp_dir) / "audit_logs.json"
            storage_path.write_text(json.dumps([{"event_id": "EVT-BAD"}]), encoding="utf-8")
            service_patch, client = self._client_with_storage(storage_path)
            with service_patch:
                response = client.get("/audit-logs")

            self.assertEqual(response.status_code, 500)
            self.assertEqual(response.json()["detail"], "Audit logs could not be retrieved.")


if __name__ == "__main__":
    unittest.main()
