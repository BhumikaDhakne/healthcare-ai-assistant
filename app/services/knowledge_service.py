from datetime import datetime, timezone
from pathlib import Path

from app.exceptions import KnowledgeCatalogError
from app.rag.ingest import split_into_sections
from app.schemas.knowledge_schema import (
    KnowledgeDocumentResponse,
    KnowledgeSectionResponse,
)


class KnowledgeService:
    """Builds a public SOP catalog from the source documents used by RAG."""

    def __init__(self, documents_path: str | Path = "knowledge/documents"):
        self.documents_path = Path(documents_path)

    def get_documents(self) -> list[KnowledgeDocumentResponse]:
        if not self.documents_path.exists():
            return []

        try:
            document_paths = sorted(self.documents_path.glob("*.txt"))
        except OSError as error:
            raise KnowledgeCatalogError("Unable to read knowledge documents.") from error

        documents = []
        for document_path in document_paths:
            try:
                documents.append(self._build_document(document_path))
            except FileNotFoundError:
                # A file removed after discovery is simply absent from the catalog.
                continue
            except OSError as error:
                raise KnowledgeCatalogError("Unable to read a knowledge document.") from error

        return documents

    def _build_document(self, document_path: Path) -> KnowledgeDocumentResponse:
        text = document_path.read_text(encoding="utf-8")
        extracted_sections = split_into_sections(text)
        category = self._category_from_title(text)

        section_details = []
        for section in extracted_sections:
            identifier, title = section["section"].split(". ", maxsplit=1)
            section_details.append(
                KnowledgeSectionResponse(
                    identifier=identifier,
                    title=title,
                    content=section["text"],
                )
            )

        return KnowledgeDocumentResponse(
            name=document_path.name,
            department=category,
            category=category,
            document_type="SOP" if self._first_line(text).endswith(" SOP") else None,
            section_count=len(section_details),
            last_updated=datetime.fromtimestamp(
                document_path.stat().st_mtime,
                tz=timezone.utc,
            ),
            description=None,
            sections=[f"{section.identifier}. {section.title}" for section in section_details],
            section_details=section_details,
        )

    @staticmethod
    def _first_line(text: str) -> str:
        return next((line.strip() for line in text.splitlines() if line.strip()), "")

    @classmethod
    def _category_from_title(cls, text: str) -> str | None:
        title = cls._first_line(text)
        if not title.endswith(" SOP"):
            return None
        return title.removesuffix(" SOP")
