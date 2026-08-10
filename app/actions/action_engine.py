from app.actions.action_registry import ACTION_REGISTRY
from app.schemas.ai_response_schema import AIResponse
from app.schemas.action_result_schema import ActionResult
from app.services.audit_service import AuditService


class ActionEngine:

    def execute_actions(self, event_id: str, response: AIResponse) -> list[ActionResult]:

        results = []
        audit_service = AuditService()

        for action in response.automation_actions:

            executor = ACTION_REGISTRY.get(action.action)

            if executor:

                result = executor.execute(action)
                results.append(result)
                try:
                    audit_service.log_action(
                        event_id,
                        result,
                        action.target_team,
                    )
                except Exception as e:
                    print(f"Audit logging failed: {e}")

            else:

                print(f"No executor found for {action.action}")

        return results
