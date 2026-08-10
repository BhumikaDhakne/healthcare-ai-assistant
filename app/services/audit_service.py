from app.schemas.audit_log_schema import AuditLog
from app.schemas.action_result_schema import ActionResult
from app.repositories.audit_repository import AuditRepository


class AuditService:

    def __init__(self, repository: AuditRepository | None = None):
        self.repository = repository or AuditRepository()

    def log_action(
        self,
        event_id: str,
        action_result: ActionResult,
        target_team: str | None = None,
    ) -> AuditLog:

        audit_log = AuditLog(
            event_id=event_id,
            action=action_result.action,
            status=action_result.status,
            message=action_result.message,
            target_team=target_team,
        )

        self.repository.append(audit_log)

        print("=" * 50)
        print("AUDIT LOG CREATED")
        print(audit_log.model_dump())
        print("=" * 50)

        return audit_log

    def get_all_logs(self):
        return self.repository.get_all()
