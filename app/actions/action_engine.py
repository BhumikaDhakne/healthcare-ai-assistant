from app.actions.action_registry import ACTION_REGISTRY
from app.schemas.ai_response_schema import AIResponse
from app.schemas.action_result_schema import ActionResult
from app.services.audit_service import AuditService


class ActionEngine:

    def __init__(self, audit_service: AuditService | None = None):
        self.audit_service = audit_service or AuditService()

    def execute_actions(self, event_id: str, response: AIResponse) -> list[ActionResult]:

        results = []

        for action in response.automation_actions:

            executor = ACTION_REGISTRY.get(action.action)

            if executor:

                try:
                    result = executor.execute(action)
                except Exception as error:
                    result = ActionResult(
                        action=action.action,
                        status="FAILED",
                        message=f"Action execution failed: {error}",
                    )

            else:

                result = ActionResult(
                    action=action.action,
                    status="FAILED",
                    message=f"Unsupported action: no executor registered for {action.action}.",
                )

            results.append(result)
            try:
                self.audit_service.log_action(
                    event_id,
                    result,
                    action.target_team,
                )
            except Exception as error:
                print(f"Audit logging failed: {error}")

        return results
