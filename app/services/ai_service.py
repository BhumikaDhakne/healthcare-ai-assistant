from app.models.event import OperationalEvent
from app.schemas.ai_response_schema import AIResponse
from app.prompts.user_prompt import build_user_prompt
from app.prompts.system_prompt import SYSTEM_PROMPT
from app.exceptions import AIServiceError
from app.services.rag_service import RAGService

import os
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError


load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


class AIService:

    def __init__(self, rag_service: RAGService | None = None):
        self._rag_error: Exception | None = None
        if rag_service is not None:
            self.rag_service = rag_service
        else:
            try:
                self.rag_service = RAGService()
            except Exception as error:
                self.rag_service = None
                self._rag_error = error

    def analyze_event(self, event: OperationalEvent) -> AIResponse:

        if self._rag_error is not None or self.rag_service is None:
            raise AIServiceError("Operational knowledge retrieval failed.") from self._rag_error

        try:
            retrieved_context = self.rag_service.search(
                query=event.event_description,
                top_k=3
            )
        except Exception as error:
            raise AIServiceError("Operational knowledge retrieval failed.") from error

        try:
            print("\n" + "=" * 60)
            print("RAG CONTEXT RETRIEVED")
            print("=" * 60)

            for result in retrieved_context:
                print(f"SOURCE  : {result['source']}")
                print(f"SECTION : {result['section']}")
                print("-" * 60)

                print("=" * 60)
            knowledge_context = ""

            for result in retrieved_context:

                knowledge_context += f"""
SOURCE: {result["source"]}
SECTION: {result["section"]}

{result["content"]}

--------------------------------
"""

            system_prompt = f"""
{SYSTEM_PROMPT}

OPERATIONAL KNOWLEDGE

The following information has been retrieved from the organization's
operational SOP knowledge base.

Use this information as the primary source for:

- Operational procedures
- Resolution steps
- Escalation handling
- Team ownership
- Recommended actions
- Automation actions

Do not invent organization-specific procedures that are not supported
by the retrieved knowledge.

If the retrieved knowledge does not contain enough information for a
specific operational decision, do not fabricate a company policy.

RETRIEVED KNOWLEDGE:

{knowledge_context}
"""

            user_prompt = build_user_prompt(event)

            response = client.responses.parse(
                model="gpt-4.1-mini",
                input=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                text_format=AIResponse
            )

            return response.output_parsed

        except OpenAIError as e:

            raise AIServiceError(
                "AI Services Failed"
            ) from e

'''
        return AIResponse(
            summary="Member appointment scheduling issue requires timely follow-up.",
            business_impact=(
                "The delay may disrupt continuity of care, increase call-center "
                "volume, and negatively affect member satisfaction."
            ),
            priority="High",
            analysis=(
                "The reported operational issue may prevent the member from "
                "receiving the intended service within the expected timeframe. "
                "Care coordination should validate the appointment status and "
                "identify any scheduling or authorization barriers."
            ),
            recommended_actions=[
                "Contact the member to confirm the requested appointment details.",
                "Verify provider availability and any required authorization.",
                "Escalate to care coordination if an appointment cannot be scheduled promptly.",
                "Document the resolution and notify the member of the next steps.",
            ],
        )'''

