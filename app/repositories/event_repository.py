import json
import os
import tempfile
from pathlib import Path
from threading import RLock

from pydantic import ValidationError

from app.exceptions import EventPersistenceError
from app.schemas.operational_event_schema import PersistedOperationalEvent


_storage_lock = RLock()


class EventRepository:
    """Stores processed operational events in a local JSON array."""

    def __init__(self, storage_path: str | Path = "data/operational_events.json"):
        self.storage_path = Path(storage_path)

    def save(self, event: PersistedOperationalEvent) -> PersistedOperationalEvent:
        with _storage_lock:
            records = self._read_records()
            records.append(event.model_dump(mode="json"))
            self._write_records(records)
        return event

    def get_all(self) -> list[PersistedOperationalEvent]:
        with _storage_lock:
            records = self._read_records()

        try:
            return [PersistedOperationalEvent.model_validate(record) for record in records]
        except ValidationError as error:
            raise EventPersistenceError("Stored operational event data is invalid.") from error

    def get_by_id(self, event_id: str) -> PersistedOperationalEvent | None:
        for event in reversed(self.get_all()):
            if event.event_id == event_id:
                return event
        return None

    def _read_records(self) -> list[dict]:
        if not self.storage_path.exists() or self.storage_path.stat().st_size == 0:
            return []

        try:
            with self.storage_path.open("r", encoding="utf-8") as storage_file:
                records = json.load(storage_file)
        except (OSError, json.JSONDecodeError) as error:
            raise EventPersistenceError("Unable to read operational event storage.") from error

        if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
            raise EventPersistenceError("Operational event storage has an invalid format.")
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
            raise EventPersistenceError("Unable to save operational event storage.") from error
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
