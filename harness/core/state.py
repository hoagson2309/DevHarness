
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime, timezone
from uuid import uuid4


class AgentStatus(str, Enum):
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    VERIFYING = "verifying"
    RECOVERING = "recovering"
    COMPLETED = "completed"
    FAILED = "failed"
    INTERRUPTED = "interrupted"


@dataclass
class AgentState:
    task: str

    session_id: str = field(
        default_factory=lambda: uuid4().hex
    )

    status: AgentStatus = AgentStatus.IDLE

    iteration: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: int = 0
    errors: int = 0

    plan: list = field(default_factory=list)

    verification_required: bool = False
    verification_passed: bool = False

    final_response: str = ""

    created_at: str = field(
        default_factory=lambda:
        datetime.now(timezone.utc).isoformat()
    )

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    def to_dict(self):
        data = asdict(self)
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data):
        data = dict(data)
        data["status"] = AgentStatus(data["status"])
        return cls(**data)
