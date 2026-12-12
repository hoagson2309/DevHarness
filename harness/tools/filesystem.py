
from pathlib import Path
import difflib

WORKSPACE = (
    Path(__file__).resolve().parents[2] / "workspace"
).resolve()

MAX_FILE_SIZE = 100_000

EXCLUDED = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    ".env",
    ".env.local",
}


def safe_path(path: str) -> Path:
    relative = Path(path)

    if relative.is_absolute() or relative.drive:
        raise PermissionError("Use a relative path.")

    if any(
        part in EXCLUDED or part.startswith(".env.")
        for part in relative.parts
    ):
        raise PermissionError("Restricted file or directory.")

    target = (WORKSPACE / relative).resolve()

    if not target.is_relative_to(WORKSPACE):
        raise PermissionError(
            "Access outside workspace is forbidden."
        )

    if any(
        part in EXCLUDED or part.startswith(".env.")
        for part in target.relative_to(WORKSPACE).parts
    ):
        raise PermissionError("Restricted path.")

    return target


def read_file(path: str) -> str:
    target = safe_path(path)

    if not target.is_file():
        raise FileNotFoundError(path)

    if target.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File is too large.")

    return target.read_text(encoding="utf-8")


def list_files(path: str = ".") -> str:
    directory = safe_path(path)

    if not directory.is_dir():
        raise NotADirectoryError(path)

    results = []

    for file in directory.rglob("*"):
        if not file.is_file():
            continue

        relative = file.relative_to(WORKSPACE)

        try:
            safe_path(str(relative))
        except PermissionError:
            continue

        results.append(relative.as_posix())

        if len(results) >= 500:
            break

    return "\n".join(sorted(results)) or "No files found."


def search_code(query: str, path: str = ".") -> str:
    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    directory = safe_path(path)

    if not directory.is_dir():
        raise NotADirectoryError(path)

    results = []

    for file in directory.rglob("*"):
        if not file.is_file():
            continue

        relative = file.relative_to(WORKSPACE)

        try:
            content = read_file(str(relative))
        except (OSError, ValueError):
            continue

        for number, line in enumerate(
            content.splitlines(), start=1
        ):
            if query.lower() in line.lower():
                results.append(
                    f"{relative}:{number}: {line[:500]}"
                )

            if len(results) >= 100:
                return "\n".join(results)

    return "\n".join(results) or "No matches found."


def write_file(path: str, content: str) -> str:
    target = safe_path(path)

    if len(content.encode("utf-8")) > MAX_FILE_SIZE:
        raise ValueError("Content is too large.")

    existed = target.exists()
    old_content = read_file(path) if existed else ""

    if existed and old_content == content:
        return "No changes needed."

    diff = "".join(
        difflib.unified_diff(
            old_content.splitlines(keepends=True),
            content.splitlines(keepends=True),
            fromfile=f"before/{path}",
            tofile=f"after/{path}",
        )
    )

    print("\n--- Proposed file changes ---")
    print(f"Target: {path}")
    print(repr(diff) if not diff.isprintable()
          and "\x1b" in diff else diff)

    approval = input("Apply changes? [y/N]: ")

    if approval.strip().lower() not in ("y", "yes"):
        return "User rejected the changes."

    if safe_path(path) != target:
        return "Target changed. Write cancelled."

    if target.exists() != existed:
        return "File state changed. Write cancelled."

    if existed and read_file(path) != old_content:
        return "File changed. Write cancelled."

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

    return f"Successfully updated {path}"
