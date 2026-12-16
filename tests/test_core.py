
import pytest

from harness.config import Config

from harness.core.state import (
    AgentState,
    AgentStatus,
)

from harness.core.planner import Planner
from harness.core.task_manager import TaskManager

from harness.core.budget import (
    BudgetManager,
    BudgetExceeded,
)

from harness.core.context import (
    ContextManager,
    ContextLimitExceeded,
)

from harness.core.checkpoint import (
    CheckpointManager,
)

from harness.core.retry import RetryPolicy


def test_agent_state():

    state = AgentState(task="Test task")

    assert state.status == AgentStatus.IDLE
    assert state.iteration == 0
    assert state.total_tokens == 0


def test_state_serialization():

    state = AgentState(task="Example")
    state.status = AgentStatus.EXECUTING

    restored = AgentState.from_dict(
        state.to_dict()
    )

    assert restored.task == state.task
    assert restored.status == state.status
    assert restored.session_id == state.session_id


def test_planner():

    plan = Planner().create_plan(
        "Fix the failing tests"
    )

    assert len(plan) == 7
    assert all(
        step["status"] == "pending"
        for step in plan
    )


def test_task_manager():

    plan = Planner().create_plan(
        "Fix the bug"
    )

    manager = TaskManager(plan)

    step = manager.start_next()

    assert step["status"] == "in_progress"

    manager.complete(step["id"])

    assert step["status"] == "completed"
    assert manager.progress() > 0


def test_token_budget():

    state = AgentState(task="Test")

    state.input_tokens = (
        Config.MAX_TOTAL_TOKENS
    )

    budget = BudgetManager(state)

    with pytest.raises(BudgetExceeded):
        budget.check()


def test_iteration_budget():

    state = AgentState(task="Test")

    state.iteration = (
        Config.MAX_ITERATIONS
    )

    budget = BudgetManager(state)

    with pytest.raises(BudgetExceeded):
        budget.check()


def test_context_limit():

    manager = ContextManager()
    manager.max_chars = 100

    messages = [{
        "role": "user",
        "content": "x" * 200,
    }]

    with pytest.raises(ContextLimitExceeded):
        manager.check(messages)


def test_output_truncation():

    manager = ContextManager()

    output = "x" * 20000

    result = manager.truncate_output(
        output
    )

    assert len(result) <= (
        manager.MAX_TOOL_OUTPUT
    )

    assert "truncated" in result


def test_checkpoint(tmp_path):

    manager = CheckpointManager()

    manager.directory = tmp_path
    manager.file = tmp_path / "latest.json"

    state = AgentState(
        task="Recover this task"
    )

    state.iteration = 4

    state.status = (
        AgentStatus.INTERRUPTED
    )

    manager.save(state)

    restored = manager.load()

    assert restored.task == state.task
    assert restored.iteration == 4

    assert (
        restored.status
        == AgentStatus.INTERRUPTED
    )


def test_retry_success():

    policy = RetryPolicy()

    result = policy.execute(
        lambda: "success"
    )

    assert result == "success"


def test_retry_permanent_error():

    policy = RetryPolicy()

    attempts = []

    def fail():
        attempts.append(1)
        raise ValueError("Invalid input")

    with pytest.raises(ValueError):
        policy.execute(fail)

    assert len(attempts) == 1
