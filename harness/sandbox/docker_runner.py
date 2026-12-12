
import subprocess
import threading
import time
import uuid
import json

from dataclasses import dataclass, asdict

from harness.tools import filesystem


@dataclass
class ExecutionResult:
    success: bool
    exit_code: int
    output: str
    duration: float
    timed_out: bool = False

    def to_json(self):
        return json.dumps(asdict(self))


class DockerRunner:

    IMAGE = "devharness-sandbox:1.0"

    MAX_OUTPUT = 20_000

    def __init__(self, timeout: int = 30):
        self.timeout = timeout

    def run(self, command: list[str]) -> ExecutionResult:

        container_name = (
            f"devharness-{uuid.uuid4().hex[:12]}"
        )

        start = time.perf_counter()

        workspace = filesystem.WORKSPACE.resolve()

        docker_command = [
            "docker", "run",
            "--rm",
            "--name", container_name,

            "--pull", "never",
            "--network", "none",
            "--memory", "512m",
            "--memory-swap", "512m",
            "--cpus", "1.0",
            "--pids-limit", "64",

            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "--user", "10001:10001",

            "--read-only",
            "--log-driver", "none",
            "--tmpfs",
            "/tmp:rw,exec,nosuid,nodev,size=128m",

            "--mount",
            (
                f"type=bind,source={workspace},"
                "target=/workspace,readonly"
            ),

            "--workdir", "/workspace",

            self.IMAGE,
            *command,
        ]

        output_buffer = bytearray()

        def drain_output(stream):
            while chunk := stream.read(4096):
                remaining = (
                    self.MAX_OUTPUT - len(output_buffer)
                )

                if remaining > 0:
                    output_buffer.extend(
                        chunk[:remaining]
                    )

        process = None
        reader = None

        def cleanup():
            try:
                subprocess.run(
                    [
                        "docker", "rm",
                        "-f", container_name
                    ],
                    capture_output=True,
                    timeout=10,
                    check=False,
                )
            except (OSError, subprocess.TimeoutExpired):
                pass

        try:
            process = subprocess.Popen(
                docker_command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                shell=False,
            )

            reader = threading.Thread(
                target=drain_output,
                args=(process.stdout,),
                daemon=True,
            )

            reader.start()

            exit_code = process.wait(
                timeout=self.timeout
            )

            reader.join(timeout=3)

            output = output_buffer.decode(
                "utf-8", errors="replace"
            )

            return ExecutionResult(
                success=exit_code == 0,
                exit_code=exit_code,
                output=output,
                duration=round(
                    time.perf_counter() - start, 3
                ),
            )

        except subprocess.TimeoutExpired:

            if process:
                process.kill()
                process.wait()

            return ExecutionResult(
                success=False,
                exit_code=-1,
                output="Execution timed out.",
                duration=round(
                    time.perf_counter() - start, 3
                ),
                timed_out=True,
            )

        except OSError as error:

            return ExecutionResult(
                success=False,
                exit_code=-1,
                output=str(error),
                duration=round(
                    time.perf_counter() - start, 3
                ),
            )

        finally:
            if process and process.poll() is None:
                process.kill()
                process.wait()

            cleanup()

            if reader:
                reader.join(timeout=3)
