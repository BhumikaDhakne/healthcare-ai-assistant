from app.actions.action_registry import ACTION_REGISTRY
from app.schemas.ai_response_schema import AIResponse
from app.schemas.action_result_schema import ActionResult


class ActionEngine:

    def execute_actions(self, response: AIResponse) -> list[ActionResult]:

        results = []

        for action in response.automation_actions:

            executor = ACTION_REGISTRY.get(action.action)

            if executor:

                result = executor.execute(action)
                results.append(result)

            else:

                print(f"No executor found for {action.action}")

        return results