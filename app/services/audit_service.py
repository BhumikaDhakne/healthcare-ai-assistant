from app.schemas.audit_log_schema import AuditLog
from app.schemas.action_result_schema import ActionResult


class AuditService:

    def log_action(
        self,
        event_id: str,
        action_result: ActionResult
    ) -> AuditLog:

        audit_log = AuditLog(
            event_id=event_id,
            action=action_result.action,
            status=action_result.status,
            message=action_result.message
        )

        print("=" * 50)
        print("AUDIT LOG CREATED")
        print(audit_log.model_dump())
        print("=" * 50)

        return audit_log