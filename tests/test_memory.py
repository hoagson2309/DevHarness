
import pytest

from harness.core.state import (
    AgentState,
    AgentStatus,
)

from harness.core.context import ContextManager
from harness.memory.database import Database
from harness.memory.repository import SessionRepository
from harness.memory.semantic import (
    SemanticMemory,
    cosine_similarity,
)
from harness.memory.indexer import WorkspaceIndexer
from harness.memory.manager import MemoryManager
from harness.tools import filesystem


class FakeEmbeddings:

    model = "fake-model"

    def embed(self, text):

        text = text.lower()

        if "calculator" in text:
            return [1.0, 0.0, 0.0]

        if "firmware" in text:
            return [0.0, 1.0, 0.0]

        return [0.0, 0.0, 1.0]

    def embed_many(self, texts):

        return [
            self.embed(text)
            for text in texts
        ]


@pytest.fixture
def database(tmp_path):

    return Database(
        tmp_path / "test.db"
    )


@pytest.fixture
def embeddings():

    return FakeEmbeddings()


@pytest.fixture
def workspace(tmp_path, monkeypatch):

    directory = tmp_path / "workspace"
    directory.mkdir()

    monkeypatch.setattr(
        filesystem,
        "WORKSPACE",
        directory,
    )

    return directory


def test_database_creation(database):

    assert database.path.exists()


def test_save_session(database):

    repository = SessionRepository(database)

    state = AgentState(
        task="Fix calculator"
    )

    repository.save(state)

    restored = repository.get(
        state.session_id
    )

    assert restored.task == state.task
    assert restored.session_id == state.session_id


def test_update_session(database):

    repository = SessionRepository(database)

    state = AgentState(task="Example")

    repository.save(state)

    state.status = AgentStatus.COMPLETED
    state.iteration = 5

    repository.save(state)

    restored = repository.get(
        state.session_id
    )

    assert restored.status == AgentStatus.COMPLETED
    assert restored.iteration == 5
    assert len(repository.list()) == 1


def test_multiple_sessions(database):

    repository = SessionRepository(database)

    repository.save(
        AgentState(task="First")
    )

    repository.save(
        AgentState(task="Second")
    )

    assert len(repository.list()) == 2


def test_cosine_identical():

    result = cosine_similarity(
        [1.0, 0.0],
        [1.0, 0.0],
    )

    assert result == pytest.approx(1.0)


def test_cosine_orthogonal():

    result = cosine_similarity(
        [1.0, 0.0],
        [0.0, 1.0],
    )

    assert result == pytest.approx(0.0)


def test_cosine_zero_vector():

    assert cosine_similarity(
        [0.0, 0.0],
        [1.0, 0.0],
    ) == 0.0


def test_cosine_invalid_dimensions():

    with pytest.raises(ValueError):

        cosine_similarity(
            [1.0],
            [1.0, 2.0],
        )


def test_semantic_memory(
    database,
    embeddings,
):

    repository = SessionRepository(database)

    state = AgentState(
        task="Fix calculator"
    )

    state.status = AgentStatus.COMPLETED

    repository.save(state)

    memory = SemanticMemory(
        database,
        embeddings,
    )

    memory.add(
        state.session_id,
        "Repaired calculator arithmetic",
    )

    results = memory.search(
        "calculator bug"
    )

    assert len(results) == 1
    assert results[0]["score"] == pytest.approx(1.0)


def test_failed_memory_not_retrieved(
    database,
    embeddings,
):

    repository = SessionRepository(database)

    state = AgentState(task="Fix calculator")
    state.status = AgentStatus.FAILED

    repository.save(state)

    memory = SemanticMemory(
        database,
        embeddings,
    )

    memory.add(
        state.session_id,
        "Calculator repair failed",
    )

    assert memory.search("calculator") == []


def test_workspace_index(
    database,
    embeddings,
    workspace,
):

    (workspace / "calculator.py").write_text(
        "def add(a, b): return a + b",
        encoding="utf-8",
    )

    indexer = WorkspaceIndexer(
        database,
        embeddings,
    )

    result = indexer.index()

    assert result["indexed"] == 1

    results = indexer.search("calculator")

    assert len(results) == 1
    assert results[0]["path"] == "calculator.py"


def test_incremental_index(
    database,
    embeddings,
    workspace,
):

    (workspace / "calculator.py").write_text(
        "def add(a, b): return a + b",
        encoding="utf-8",
    )

    indexer = WorkspaceIndexer(
        database,
        embeddings,
    )

    indexer.index()

    result = indexer.index()

    assert result["indexed"] == 0
    assert result["unchanged"] == 1


def test_stale_index(
    database,
    embeddings,
    workspace,
):

    file = workspace / "calculator.py"

    file.write_text(
        "original",
        encoding="utf-8",
    )

    indexer = WorkspaceIndexer(
        database,
        embeddings,
    )

    indexer.index()

    file.write_text(
        "updated",
        encoding="utf-8",
    )

    assert indexer.search("calculator") == []

    indexer.index()

    results = indexer.search("calculator")

    assert results[0]["content"] == "updated"


def test_deleted_file(
    database,
    embeddings,
    workspace,
):

    file = workspace / "calculator.py"

    file.write_text(
        "example",
        encoding="utf-8",
    )

    indexer = WorkspaceIndexer(
        database,
        embeddings,
    )

    indexer.index()

    file.unlink()

    indexer.index()

    assert indexer.search("calculator") == []


def test_memory_manager(
    database,
    embeddings,
):

    manager = MemoryManager(
        database,
        embeddings,
    )

    state = AgentState(
        task="Fix calculator"
    )

    state.status = AgentStatus.COMPLETED
    state.final_response = "Calculator fixed"

    manager.remember(state)

    results = manager.semantic.search(
        "calculator"
    )

    assert len(results) == 1
    assert "Calculator fixed" in results[0]["content"]


def test_context_compression():

    manager = ContextManager()
    manager.max_chars = 6000

    messages = [
        {
            "role": "developer",
            "content": "System instructions",
        },
        {
            "role": "user",
            "content": "Fix the bug",
        },
    ]

    for index in range(10):

        messages.extend([
            {
                "type": "function_call",
                "call_id": f"call_{index}",
                "name": "read_file",
                "arguments": '{"path":"example.py"}',
            },
            {
                "type": "function_call_output",
                "call_id": f"call_{index}",
                "output": "x" * 1500,
            },
        ])

    compressed = manager.compact(messages)

    assert compressed[0] == messages[0]
    assert compressed[1] == messages[1]
    assert manager.size(compressed) <= 6000


def test_context_does_not_split_tool_pair():

    manager = ContextManager()

    call = {
        "type": "function_call",
        "call_id": "call_1",
    }

    result = {
        "type": "function_call_output",
        "call_id": "call_1",
    }

    assert not manager.is_safe_boundary(
        [call],
        [result],
    )
