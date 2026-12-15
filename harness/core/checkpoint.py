
import json
import os

from pathlib import Path

from harness.core.state import AgentState


ROOT = Path(__file__).resolve().parents[2]


class CheckpointManager:

    def __init__(self):
        self.directory = ROOT / "checkpoints"
        self.directory.mkdir(exist_ok=True)

        self.file = self.directory / "latest.json"

    def save(self, state: AgentState):

        temporary = self.file.with_suffix(".tmp")

        with temporary.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                state.to_dict(),
                file,
                indent=4,
                ensure_ascii=False,
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(temporary, self.file)

    def load(self):

        if not self.file.exists():
            return None

        with self.file.open(
            "r",
            encoding="utf-8",
        ) as file:

            data = json.load(file)

        return AgentState.from_dict(data)
