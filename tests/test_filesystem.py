
import pytest

from harness.tools import filesystem


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(
        filesystem,
        "WORKSPACE",
        tmp_path,
    )

    (tmp_path / "example.py").write_text(
        "def hello():\n    return 'Hello'\n",
        encoding="utf-8",
    )

    return tmp_path


def test_read_file(workspace):
    result = filesystem.read_file("example.py")

    assert "def hello()" in result


def test_list_files(workspace):
    result = filesystem.list_files(".")

    assert "example.py" in result


def test_search_code(workspace):
    result = filesystem.search_code("hello")

    assert "example.py:1" in result


def test_path_traversal(workspace):
    with pytest.raises(PermissionError):
        filesystem.read_file("../secret.txt")


def test_missing_file(workspace):
    with pytest.raises(FileNotFoundError):
        filesystem.read_file("missing.py")


def test_restricted_file(workspace):
    with pytest.raises(PermissionError):
        filesystem.read_file(".env")


def test_write_file_approved(workspace, monkeypatch):
    monkeypatch.setattr(
        "builtins.input",
        lambda _: "y",
    )

    filesystem.write_file(
        "new.py",
        "print('Hello')",
    )

    assert (workspace / "new.py").read_text(
        encoding="utf-8"
    ) == "print('Hello')"


def test_write_file_rejected(workspace, monkeypatch):
    monkeypatch.setattr(
        "builtins.input",
        lambda _: "n",
    )

    original = filesystem.read_file("example.py")

    filesystem.write_file(
        "example.py",
        "modified content",
    )

    assert filesystem.read_file(
        "example.py"
    ) == original
