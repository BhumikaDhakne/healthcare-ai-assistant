from app.actions.base_action import BaseAction
from app.schemas.ai_response_schema import AutomationAction
from app.schemas.action_result_schema import ActionResult
from app.services.email_service import EmailService
from app.services.directory_service import DirectoryService


class EmailAction(BaseAction):

    def execute(self, action: AutomationAction) -> ActionResult:
        directory_service = DirectoryService()
        recipient = directory_service.get_email(action.target_team)
        if recipient is None:
            return ActionResult(
                action=action.action,
                status="FAILED",
                message=f"No email configured for {action.target_team}."
            )

        email_service = EmailService()
            
        result = email_service.send_email(
            recipient,
            "Healthcare Operational Alert",
            action.message
        )

        if result:

            print("=" * 50)
            print("ACTION : EMAIL SENT")
            print(f"TEAM    : {action.target_team}")
            print(f"MESSAGE : {action.message}")
            print("=" * 50)

            return ActionResult(
                action=action.action,
                status="SUCCESS",
                message="Email sent successfully."
            )

        return ActionResult(
            action=action.action,
            status="FAILED",
            message="Email sending failed."
        )