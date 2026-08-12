import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.exceptions import AIServiceError
from app.models.event import OperationalEvent
from app.services.ai_service import AIService


class FailingRAGService:
    def search(self, query, top_k):
        raise RuntimeError("vector store unavailable")


class AIServiceTests(unittest.TestCase):
    def test_rag_failure_becomes_controlled_ai_service_error(self):
        service = AIService(rag_service=FailingRAGService())
        event = OperationalEvent("EVT-1", "MEM-1", "Diagnostics", "Delay", "Test event.")

        with self.assertRaises(AIServiceError):
            service.analyze_event(event)

    def test_post_returns_controlled_error_when_rag_fails(self):
        service = AIService(rag_service=FailingRAGService())
        with patch.object(main, "ai_service", service):
            response = TestClient(main.app).post(
                "/operational-events",
                json={
                    "event_id": "EVT-RAG-FAILURE-001",
                    "member_id": "MEM-1",
                    "department": "Diagnostics",
                    "issue": "Delay",
                    "event_description": "Test event.",
                },
            )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"], "AI service is temporarily unavailable.")


if __name__ == "__main__":
    unittest.main()
