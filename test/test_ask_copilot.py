import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.exceptions import AskCopilotError
from app.schemas.query_history_schema import QueryHistoryRecord
from app.services.ask_copilot_service import (
    INSUFFICIENT_KNOWLEDGE_ANSWER,
    AskCopilotService,
)


class FakeRAGService:
    def __init__(self, results):
        self.results = results
        self.calls = []

    def search(self, query, top_k):
        self.calls.append((query, top_k))
        return self.results


class FakeResponses:
    def __init__(self, answer):
        self.answer = answer
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(output_text=self.answer)


class FakeOpenAIClient:
    def __init__(self, answer):
        self.responses = FakeResponses(answer)


class FakeQueryHistoryRepository:
    def __init__(self, records=None):
        self.records = records or []
        self.saved_records = []

    def save(self, record):
        self.saved_records.append(record)
        return record

    def get_all(self):
        return self.records


class AskCopilotTests(unittest.TestCase):
    def _service(
        self,
        source,
        section,
        content,
        answer="Follow the retrieved SOP steps.",
    ):
        return AskCopilotService(
            rag_service=FakeRAGService(
                [
                    {
                        "source": source,
                        "section": section,
                        "content": content,
                    }
                ]
            ),
            client=FakeOpenAIClient(answer),
        )

    def test_questions_return_their_retrieved_sop_sources(self):
        cases = [
            (
                "What should I do if the phlebotomist has not arrived?",
                "lab_sop.txt",
                "6. PHLEBOTOMIST NOT ARRIVED",
            ),
            (
                "What should I do if medicine has not been delivered after the expected timeline?",
                "medicine_sop.txt",
                "5. MEDICINE NOT DELIVERED",
            ),
            (
                "What should I do if the requested doctor is unavailable?",
                "cashless_appointment_sop.txt",
                "4. DOCTOR AVAILABILITY",
            ),
        ]

        for question, document, section in cases:
            with self.subTest(question=question):
                service = self._service(
                    document,
                    section,
                    f"{section}\nSOP content.",
                )

                response = service.ask(question)

                self.assertEqual(
                    response.sources[0].document,
                    document,
                )
                self.assertEqual(
                    response.sources[0].section,
                    section,
                )
                self.assertTrue(
                    response.sources[0].excerpt.startswith(section)
                )
                self.assertEqual(
                    service.rag_service.calls,
                    [(question, 3)],
                )

    def test_empty_question_returns_controlled_validation_error(self):
        response = TestClient(main.app).post(
            "/ask",
            json={"question": "   "},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Question cannot be empty.",
        )

    def test_empty_retrieval_returns_grounded_insufficient_knowledge_response(self):
        rag_service = FakeRAGService([])
        client = FakeOpenAIClient("This must not be used.")

        service = AskCopilotService(
            rag_service=rag_service,
            client=client,
        )

        response = service.ask("What is the cafeteria menu?")

        self.assertEqual(
            response.answer,
            INSUFFICIENT_KNOWLEDGE_ANSWER,
        )
        self.assertEqual(response.sources, [])
        self.assertEqual(client.responses.calls, [])

    def test_api_returns_explicit_response_shape(self):
        service = self._service(
            "lab_sop.txt",
            "6. PHLEBOTOMIST NOT ARRIVED",
            "6. PHLEBOTOMIST NOT ARRIVED\nContact the network laboratory.",
            answer="Contact the network laboratory and update the user.",
        )

        fake_history_repository = FakeQueryHistoryRepository()

        with patch.object(
            main,
            "ask_copilot_service",
            service,
        ), patch.object(
            main,
            "query_history_repository",
            fake_history_repository,
        ):
            response = TestClient(main.app).post(
                "/ask",
                json={
                    "question": (
                        "What should I do if the phlebotomist "
                        "has not arrived?"
                    )
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["sources"][0]["document"],
            "lab_sop.txt",
        )
        self.assertEqual(
            response.json()["sources"][0]["section"],
            "6. PHLEBOTOMIST NOT ARRIVED",
        )

    def test_successful_ask_saves_query_history(self):
        service = self._service(
            "lab_sop.txt",
            "6. PHLEBOTOMIST NOT ARRIVED",
            "6. PHLEBOTOMIST NOT ARRIVED\nContact the network laboratory.",
            answer="Contact the network laboratory and update the user.",
        )

        fake_history_repository = FakeQueryHistoryRepository()

        question = (
            "What should I do if the phlebotomist has not arrived?"
        )

        with patch.object(
            main,
            "ask_copilot_service",
            service,
        ), patch.object(
            main,
            "query_history_repository",
            fake_history_repository,
        ):
            response = TestClient(main.app).post(
                "/ask",
                json={"question": question},
            )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(fake_history_repository.saved_records),
            1,
        )

        saved_record = fake_history_repository.saved_records[0]

        self.assertEqual(
            saved_record.question,
            question,
        )
        self.assertEqual(
            saved_record.answer,
            "Contact the network laboratory and update the user.",
        )
        self.assertEqual(
            saved_record.sources[0].document,
            "lab_sop.txt",
        )

    def test_get_ask_history_returns_saved_queries(self):
        history_record = QueryHistoryRecord(
            question=(
                "What should I do if the phlebotomist "
                "has not arrived?"
            ),
            answer=(
                "Contact the network laboratory "
                "and update the user."
            ),
            sources=[],
        )

        fake_history_repository = FakeQueryHistoryRepository(
            records=[history_record]
        )

        with patch.object(
            main,
            "query_history_repository",
            fake_history_repository,
        ):
            response = TestClient(main.app).get(
                "/ask/history"
            )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.json()),
            1,
        )

        self.assertEqual(
            response.json()[0]["question"],
            (
                "What should I do if the phlebotomist "
                "has not arrived?"
            ),
        )

        self.assertEqual(
            response.json()[0]["answer"],
            (
                "Contact the network laboratory "
                "and update the user."
            ),
        )

    def test_malformed_retrieval_metadata_returns_controlled_error(self):
        service = AskCopilotService(
            rag_service=FakeRAGService(
                [{"source": "lab_sop.txt"}]
            ),
            client=FakeOpenAIClient("Unused"),
        )

        with self.assertRaises(AskCopilotError):
            service.ask("What should I do?")


if __name__ == "__main__":
    unittest.main()