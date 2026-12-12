
from pathlib import Path

WORKSPACE = (
    Path(__file__).resolve().parents[2] / "workspace"
).resolve()


def read_file(path: str) -> str:
    file_path = (WORKSPACE / path).resolve()

    if not file_path.is_relative_to(WORKSPACE):
        raise PermissionError(
            "Access outside workspace is forbidden."
        )

    if not file_path.is_file():
        raise FileNotFoundError(path)

    if file_path.stat().st_size > 100_000:
        raise ValueError("File is too large.")

    return file_path.read_text(encoding="utf-8")


READ_FILE_SCHEMA = {
    "type": "function",
    "name": "read_file",
    "description": "Read a text file inside the workspace.",
    "parameters": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "Relative file path."
            }
        },
        "required": ["path"],
        "additionalProperties": False
    },
    "strict": True
}
