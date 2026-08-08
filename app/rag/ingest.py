from pathlib import Path

from app.services.rag_service import RAGService


DOCUMENTS_PATH = Path("knowledge/documents")


def split_into_sections(text: str) -> list[str]:
    sections = text.split("\n\n")

    chunks = []

    for section in sections:
        section = section.strip()

        if section:
            chunks.append(section)

    return chunks


def ingest_documents():

    print("Starting ingestion...")
    print(f"Looking for documents in: {DOCUMENTS_PATH.resolve()}")

    files = list(DOCUMENTS_PATH.glob("*.txt"))

    print(f"Found {len(files)} document(s)")

    rag_service = RAGService()

    for file_path in files:

        print(f"Processing: {file_path.name}")

        text = file_path.read_text(
            encoding="utf-8"
        )

        chunks = split_into_sections(text)

        print(f"Found {len(chunks)} chunks")

        for index, chunk in enumerate(chunks):

            rag_service.add_document(
                document_id=f"{file_path.stem}_{index}",
                text=chunk,
                source=file_path.name
            )

        print(f"Indexed: {file_path.name}")


if __name__ == "__main__":
    ingest_documents()