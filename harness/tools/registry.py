from dataclasses import dataclass
from typing import Callable

from harness.tools.filesystem import (
    list_files,
    read_file,
    write_file,
    search_code,
)

from harness.tools.execution import (
    run_python,
    run_tests,
    compile_cpp,
    run_binary,
)


@dataclass
class Tool:
    name: str
    description: str
    function: Callable
    parameters: dict

    def schema(self) -> dict:
        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": self.parameters,
                "required": list(self.parameters),
                "additionalProperties": False,
            },
            "strict": True,
        }


class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool):
        if tool.name in self._tools:
            raise ValueError(
                f"Tool already registered: {tool.name}"
            )

        self._tools[tool.name] = tool

    def get_schemas(self) -> list:
        return [
            tool.schema()
            for tool in self._tools.values()
        ]

    def execute(self, name: str, arguments: dict):
        if name not in self._tools:
            raise ValueError(f"Unknown tool: {name}")

        tool = self._tools[name]

        if not isinstance(arguments, dict):
            raise TypeError("Arguments must be an object.")

        if set(arguments) != set(tool.parameters):
            raise ValueError("Invalid tool arguments.")

        for key, value in arguments.items():
            if tool.parameters[key]["type"] == "string":
                if not isinstance(value, str):
                    raise TypeError(
                        f"{key} must be a string."
                    )

        return tool.function(**arguments)


def create_default_registry() -> ToolRegistry:
    registry = ToolRegistry()

    registry.register(
        Tool(
            name="read_file",
            description="Read a text file in the workspace.",
            function=read_file,
            parameters={
                "path": {"type": "string"}
            },
        )
    )

    registry.register(
        Tool(
            name="list_files",
            description=(
                "List repository files recursively. "
                "Use '.' for the workspace root."
            ),
            function=list_files,
            parameters={
                "path": {"type": "string"}
            },
        )
    )

    registry.register(
        Tool(
            name="search_code",
            description=(
                "Search source code for text and "
                "return matching file names and lines."
            ),
            function=search_code,
            parameters={
                "query": {"type": "string"},
                "path": {"type": "string"},
            },
        )
    )

    registry.register(
        Tool(
            name="write_file",
            description=(
                "Create or replace a file using its "
                "complete content. Requires user approval."
            ),
            function=write_file,
            parameters={
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
        )
    )
    
    
    registry.register(
        Tool(
            name="run_python",
            description=(
                "Execute a Python script inside "
                "an isolated Docker container."
            ),
            function=run_python,
            parameters={
                "path": {"type": "string"}
            },
        )
    )

    registry.register(
        Tool(
            name="run_tests",
            description=(
                "Run all pytest tests in the workspace "
                "and return test results."
            ),
            function=run_tests,
            parameters={},
        )
    )

    registry.register(
        Tool(
            name="compile_cpp",
            description=(
                "Compile a C or C++ source file "
                "and return compiler diagnostics."
            ),
            function=compile_cpp,
            parameters={
                "path": {"type": "string"}
            },
        )
    )

    registry.register(
        Tool(
            name="run_binary",
            description=(
                "Compile and execute a C/C++ program "
                "inside an isolated container."
            ),
            function=run_binary,
            parameters={
                "path": {"type": "string"}
            },
        )
    )

    return registry
