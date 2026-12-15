
import json

from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[2]


class EventLogger:

    def __init__(self, session_id):

        self.directory = ROOT / "logs"
        self.directory.mkdir(exist_ok=True)

        self.file = (
            self.directory / f"{session_id}.jsonl"
        )

        self.session_id = session_id

    def log(self, event_type, **data):

        event = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "session_id": self.session_id,
            "event": event_type,
            "data": data,
        }

        with self.file.open(
            "a",
            encoding="utf-8",
        ) as file:

            file.write(
                json.dumps(
                    event,
                    ensure_ascii=False,
                    default=str,
                ) + "\n"
            )

    def info(self, message):
        self.log("info", message=message)

    def error(self, message):
        self.log("error", message=message)
