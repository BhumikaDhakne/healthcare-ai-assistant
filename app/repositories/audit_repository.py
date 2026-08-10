import json
import os
import tempfile
from pathlib import Path
from threading import RLock

from pydantic import ValidationError

from app.exceptions import AuditPersistenceError
from app.schemas.audit_log_schema import AuditLog, AuditLogResponse


_audit_storage_lock = RLock()


class AuditRepository:
    """Reads and appends audit entries stored in a local JSON array."""

    def __init__(self, storage_path: str | Path = "data/audit_logs.json"):
        self.storage_path = Path(storage_path)

    def append(self, audit_log: AuditLog) -> AuditLog:
        with _audit_storage_lock:
            records = self._read_records()
            records.append(audit_log.model_dump(mode="json"))
            self._write_records(records)
        return audit_log

    def get_all(self) -> list[AuditLogResponse]:
        with _audit_storage_lock:
            records = self._read_records()

        try:
            return [AuditLogResponse.model_validate(record) for record in records]
        except ValidationError as error:
            raise AuditPersistenceError("Stored audit log data is invalid.") from error

    def _read_records(self) -> list[dict]:
        if not self.storage_path.exists() or self.storage_path.stat().st_size == 0:
            return []

        try:
            with self.storage_path.open("r", encoding="utf-8") as storage_file:
                records = json.load(storage_file)
        except (OSError, json.JSONDecodeError) as error:
            raise AuditPersistenceError("Unable to read audit log storage.") from error

        if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
            raise AuditPersistenceError("Audit log storage has an invalid format.")
        return records

    def _write_records(self, records: list[dict]) -> None:
        temp_path: str | None = None
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.storage_path.parent,
                prefix=f".{self.storage_path.stem}-",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = temp_file.name
                json.dump(records, temp_file, indent=2)
                temp_file.flush()
                os.fsync(temp_file.fileno())
            os.replace(temp_path, self.storage_path)
        except OSError as error:
            raise AuditPersistenceError("Unable to save audit log storage.") from error
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
