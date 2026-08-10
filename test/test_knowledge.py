import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.schemas.knowledge_schema import KnowledgeDocumentResponse
from app.services.knowledge_service import KnowledgeService


class KnowledgeApiTests(unittest.TestCase):
    def test_real_sop_documents_are_discovered_with_extracted_sections(self):
        documents = KnowledgeService().get_documents()
        documents_by_name = {document.name: document for document in documents}

        self.assertTrue(
            {
                "lab_sop.txt",
                "medicine_sop.txt",
                "cashless_appointment_sop.txt",
            }.issubset(documents_by_name),
        )

        lab_document = documents_by_name["lab_sop.txt"]
        self.assertEqual(lab_document.department, "LAB OPERATIONS")
        self.assertEqual(lab_document.document_type, "SOP")
        self.assertIsNone(lab_document.description)
        self.assertIsNotNone(lab_document.last_updated)
        self.assertGreater(lab_document.section_count, 0)
        self.assertEqual(lab_document.sections[0], "1. PURPOSE")
        self.assertEqual(lab_document.section_details[0].identifier, "1")
        self.assertEqual(lab_document.section_details[0].title, "PURPOSE")
        self.assertTrue(lab_document.section_details[0].content.startswith("1. PURPOSE"))

    def test_get_knowledge_returns_response_model(self):
        response = TestClient(main.app).get("/knowledge")

        self.assertEqual(response.status_code, 200)
        documents = [
            KnowledgeDocumentResponse.model_validate(document)
            for document in response.json()
        ]
        self.assertGreaterEqual(len(documents), 3)

    def test_missing_or_empty_knowledge_directory_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            empty_directory = Path(temp_dir) / "documents"
            empty_directory.mkdir()
            service = KnowledgeService(empty_directory)

            self.assertEqual(service.get_documents(), [])
            with patch.object(main, "knowledge_service", service):
                response = TestClient(main.app).get("/knowledge")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), [])

    def test_document_without_recognizable_sections_is_returned_safely(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            documents_path = Path(temp_dir)
            (documents_path / "notes.txt").write_text(
                "Unstructured notes\nThis source has no numbered uppercase headings.",
                encoding="utf-8",
            )

            document = KnowledgeService(documents_path).get_documents()[0]
            self.assertEqual(document.name, "notes.txt")
            self.assertEqual(document.section_count, 0)
            self.assertEqual(document.sections, [])
            self.assertEqual(document.section_details, [])
            self.assertIsNone(document.department)
            self.assertIsNotNone(document.last_updated)


if __name__ == "__main__":
    unittest.main()
