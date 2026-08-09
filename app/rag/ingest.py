from pathlib import Path

from app.services.rag_service import RAGService
import re

DOCUMENTS_PATH = Path("knowledge/documents")


import re


def split_into_sections(text: str) -> list[dict]:

    pattern = r"(?m)^(\d+)\.\s+(.+)$"

    matches = list(re.finditer(pattern, text))

    section_matches = []

    for match in matches:

        section_number = match.group(1)
        section_title = match.group(2).strip()

        if section_title.isupper():
            section_matches.append(
                {
                    "number": section_number,
                    "title": section_title,
                    "start": match.start()
                }
            )

    chunks = []

    for index, section in enumerate(section_matches):

        start = section["start"]

        if index + 1 < len(section_matches):
            end = section_matches[index + 1]["start"]
        else:
            end = len(text)

        section_text = text[start:end].strip()

        chunks.append(
            {
                "section": f'{section["number"]}. {section["title"]}',
                "text": section_text
            }
        )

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

        print(f"Found {len(chunks)} sections")

        for index, chunk in enumerate(chunks):

            rag_service.add_document(
                document_id=f"{file_path.stem}_{index}",
                text=chunk["text"],
                source=file_path.name,
                section=chunk["section"]
            )


if __name__ == "__main__":
    ingest_documents()