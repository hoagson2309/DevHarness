
import json
import pytest
import subprocess

from harness.tools import filesystem
from harness.tools.execution import (
    run_python,
    compile_cpp,
    run_binary,
)
from harness.sandbox.docker_runner import DockerRunner


@pytest.fixture
def workspace(tmp_path, monkeypatch):

    monkeypatch.setattr(
        filesystem,
        "WORKSPACE",
        tmp_path,
    )

    return tmp_path


@pytest.fixture(scope="module", autouse=True)
def require_docker():

    try:
        result = subprocess.run(
            [
                "docker", "image", "inspect",
                DockerRunner.IMAGE,
            ],
            capture_output=True,
            timeout=10,
        )

        if result.returncode != 0:
            pytest.skip("Sandbox image unavailable")

    except (OSError, subprocess.TimeoutExpired):
        pytest.skip("Docker unavailable")


def test_python_execution(workspace):

    (workspace / "hello.py").write_text(
        "print('Hello DevHarness')",
        encoding="utf-8",
    )

    result = json.loads(
        run_python("hello.py")
    )

    assert result["success"]
    assert "Hello DevHarness" in result["output"]


def test_python_failure(workspace):

    (workspace / "error.py").write_text(
        "raise ValueError('Example error')",
        encoding="utf-8",
    )

    result = json.loads(
        run_python("error.py")
    )

    assert not result["success"]
    assert "ValueError" in result["output"]


def test_execution_timeout():

    runner = DockerRunner(timeout=5)

    result = runner.run([
        "python",
        "-c",
        "while True: pass",
    ])

    assert result.timed_out
    assert not result.success


def test_read_only_workspace(workspace):

    (workspace / "write.py").write_text(
        "open('/workspace/new.txt', 'w').write('x')",
        encoding="utf-8",
    )

    result = json.loads(
        run_python("write.py")
    )

    assert not result["success"]
    assert not (workspace / "new.txt").exists()


def test_cpp_compilation(workspace):

    (workspace / "main.cpp").write_text(
        "int main() { return 0; }",
        encoding="utf-8",
    )

    result = json.loads(
        compile_cpp("main.cpp")
    )

    assert result["success"]


def test_cpp_execution(workspace):

    (workspace / "main.cpp").write_text(
        '#include <iostream>\n'
        'int main() {'
        'std::cout << "Hello"; return 0;'
        '}',
        encoding="utf-8",
    )

    result = json.loads(
        run_binary("main.cpp")
    )

    assert result["success"]
    assert "Hello" in result["output"]
