
from harness.sandbox.docker_runner import DockerRunner
from harness.tools.filesystem import safe_path
from harness.tools import filesystem


runner = DockerRunner(timeout=30)


def container_path(path: str) -> str:
    target = safe_path(path)

    if not target.is_file():
        raise FileNotFoundError(path)

    relative = target.relative_to(
        filesystem.WORKSPACE
    ).as_posix()

    return f"/workspace/{relative}"


def run_python(path: str) -> str:
    target = safe_path(path)

    if target.suffix != ".py":
        raise ValueError("Expected a Python file.")

    result = runner.run([
        "python",
        container_path(path),
    ])

    return result.to_json()


def run_tests() -> str:
    result = runner.run([
        "python",
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "--basetemp=/tmp/pytest",
        "/workspace",
    ])

    return result.to_json()


def compile_cpp(path: str) -> str:
    target = safe_path(path)

    if target.suffix not in {
        ".c", ".cpp", ".cc", ".cxx"
    }:
        raise ValueError("Expected a C/C++ file.")

    compiler = (
        "gcc" if target.suffix == ".c" else "g++"
    )

    standard = (
        "-std=c17"
        if target.suffix == ".c"
        else "-std=c++17"
    )

    result = runner.run([
        compiler,
        standard,
        "-Wall",
        "-Wextra",
        container_path(path),
        "-o",
        "/tmp/program",
    ])

    return result.to_json()


def run_binary(path: str) -> str:
    target = safe_path(path)

    if target.suffix not in {
        ".c", ".cpp", ".cc", ".cxx"
    }:
        raise ValueError("Expected a C/C++ file.")

    compiler = (
        "gcc" if target.suffix == ".c" else "g++"
    )

    standard = (
        "-std=c17"
        if target.suffix == ".c"
        else "-std=c++17"
    )

    result = runner.run([
        "sh",
        "-c",
        '"$1" "$2" -Wall -Wextra "$3" '
        '-o /tmp/program && /tmp/program',
        "devharness",
        compiler,
        standard,
        container_path(path),
    ])

    return result.to_json()
