import os
from collections.abc import Mapping
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from app.exceptions import AskCopilotError
from app.schemas.ask_schema import AskResponse, AskSource
from app.services.rag_service import RAGService


load_dotenv()


INSUFFICIENT_KNOWLEDGE_ANSWER = (
    "The available operational SOP knowledge does not contain enough "
    "information to answer this question."
)


class AskCopilotService:
    """Answers SOP questions using only context returned by the existing RAG service."""

    def __init__(self, rag_service: RAGService | None = None, client: Any | None = None):
        self.rag_service = rag_service or RAGService()
        self.client = client or OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def ask(self, question: str) -> AskResponse:
        try:
            retrieved_context = self.rag_service.search(query=question, top_k=3)
        except Exception as error:
            raise AskCopilotError("Operational knowledge retrieval failed.") from error

        sources, knowledge_context = self._build_sources_and_context(retrieved_context)
        if not sources:
            return AskResponse(
                answer=INSUFFICIENT_KNOWLEDGE_ANSWER,
                sources=[],
            )

        try:
            response = self.client.responses.create(
                model="gpt-4.1-mini",
                input=[
                    {
                        "role": "system",
                        "content": self._system_prompt(knowledge_context),
                    },
                    {
                        "role": "user",
                        "content": question,
                    },
                ],
            )
        except OpenAIError as error:
            raise AskCopilotError("Ops Copilot is temporarily unavailable.") from error

        answer = (response.output_text or "").strip()
        if not answer:
            raise AskCopilotError("Ops Copilot returned an empty answer.")

        return AskResponse(answer=answer, sources=sources)

    @staticmethod
    def _build_sources_and_context(
        retrieved_context: object,
    ) -> tuple[list[AskSource], str]:
        if not isinstance(retrieved_context, list):
            raise AskCopilotError("Retrieved operational knowledge has an invalid format.")

        sources = []
        context_parts = []
        for result in retrieved_context:
            if not isinstance(result, Mapping):
                raise AskCopilotError("Retrieved operational knowledge has an invalid record.")

            document = result.get("source")
            section = result.get("section")
            content = result.get("content")
            if not all(isinstance(value, str) and value.strip() for value in (document, section, content)):
                raise AskCopilotError("Retrieved operational knowledge is missing source metadata.")

            sources.append(
                AskSource(
                    document=document,
                    section=section,
                    excerpt=content[:500],
                )
            )
            context_parts.append(
                f"SOURCE: {document}\nSECTION: {section}\n\n{content}"
            )

        return sources, "\n\n--------------------------------\n\n".join(context_parts)

    @staticmethod
    def _system_prompt(knowledge_context: str) -> str:
        return f"""
You are Ask Ops Copilot, an informational assistant for healthcare operations.

Answer the user's question using ONLY the retrieved organizational SOP knowledge below.
Do not use general knowledge to add procedures, company policies, escalation rules,
timelines, or actions that are not present in the retrieved SOP text.
Do not claim that a procedure is documented unless it appears in the retrieved text.
If the retrieved knowledge is insufficient, state exactly that the available operational
SOP knowledge does not provide enough information. Keep the answer concise and useful
to an Operations Associate.

RETRIEVED OPERATIONAL KNOWLEDGE:

{knowledge_context}
"""
