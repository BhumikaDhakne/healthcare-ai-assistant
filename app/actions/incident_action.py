from app.actions.base_action import BaseAction
from app.schemas.ai_response_schema import AutomationAction


class IncidentAction(BaseAction):

    def execute(self, action: AutomationAction):

        print("=" * 50)
        print("ACTION : CREATE INCIDENT")
        print(f"TEAM    : {action.target_team}")
        print(f"MESSAGE : {action.message}")
        print("=" * 50)