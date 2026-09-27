import json
import os
import tempfile
from pathlib import Path
from threading import RLock

from pydantic import ValidationError

from app.exceptions import AskCopilotError
from app.schemas.query_history_schema import QueryHistoryRecord


_storage_lock = RLock()


class QueryHistoryRepository:
    """Stores successful Ask Ops Copilot searches in a local JSON array."""

    def __init__(self, storage_path: str | Path = "data/query_history.json"):
        self.storage_path = Path(storage_path)

    def save(self, record: QueryHistoryRecord) -> QueryHistoryRecord:
        with _storage_lock:
            records = self._read_records()
            records.append(record.model_dump(mode="json"))
            self._write_records(records)
        return record

    def get_all(self) -> list[QueryHistoryRecord]:
        with _storage_lock:
            records = self._read_records()

        try:
            return [
                QueryHistoryRecord.model_validate(record)
                for record in reversed(records)
            ]
        except ValidationError as error:
            raise AskCopilotError(
                "Stored query history data is invalid."
            ) from error

    def _read_records(self) -> list[dict]:
        if not self.storage_path.exists() or self.storage_path.stat().st_size == 0:
            return []

        try:
            with self.storage_path.open("r", encoding="utf-8") as storage_file:
                records = json.load(storage_file)
        except (OSError, json.JSONDecodeError) as error:
            raise AskCopilotError(
                "Unable to read query history storage."
            ) from error

        if not isinstance(records, list) or not all(
            isinstance(record, dict) for record in records
        ):
            raise AskCopilotError(
                "Query history storage has an invalid format."
            )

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
            raise AskCopilotError(
                "Unable to save query history storage."
            ) from error

        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass