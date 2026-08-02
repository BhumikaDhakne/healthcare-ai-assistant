from app.actions.base_action import BaseAction
from app.schemas.ai_response_schema import AutomationAction
from app.schemas.action_result_schema import ActionResult


class TicketAction(BaseAction):  # we have created this class to process ticket creation action

    def execute(self, action: AutomationAction)-> ActionResult:

        print("=" * 50)
        print("ACTION : CREATE TICKET")
        print(f"TEAM    : {action.target_team}")
        print(f"MESSAGE : {action.message}")
        print("=" * 50)

        return ActionResult(
        action=action.action,
        status="SUCCESS",
        message="Ticket created successfully."
    )