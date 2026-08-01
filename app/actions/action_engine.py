from app.actions.action_registry import ACTION_REGISTRY
from app.schemas.ai_response_schema import AIResponse
# we have created this file to Find the correct executor and delegate the work

class ActionEngine:

    def execute_actions(self, response: AIResponse):

        for action in response.automation_actions:

            executor = ACTION_REGISTRY.get(action.action)

            if executor:

                executor.execute(action)

            else:

                print(f"No executor found for {action.action}")