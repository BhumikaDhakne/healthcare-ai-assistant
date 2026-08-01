from app.actions.base_action import BaseAction
from app.schemas.ai_response_schema import AutomationAction


class NotificationAction(BaseAction):  # we have created this class to process notification action

    def execute(self, action: AutomationAction):

        print("=" * 50)
        print("ACTION : NOTIFY TEAM")
        print(f"TEAM    : {action.target_team}")
        print(f"MESSAGE : {action.message}")
        print("=" * 50)