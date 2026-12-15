
import time

from harness.config import Config


class BudgetExceeded(Exception):
    pass


class BudgetManager:

    def __init__(self, state):
        self.state = state
        self.start_time = time.monotonic()

    @property
    def elapsed(self):
        return time.monotonic() - self.start_time

    def check(self):

        if self.state.iteration >= Config.MAX_ITERATIONS:
            raise BudgetExceeded(
                "Maximum iterations reached."
            )

        if self.state.total_tokens >= Config.MAX_TOTAL_TOKENS:
            raise BudgetExceeded(
                "Token budget exceeded."
            )

        if self.state.tool_calls >= Config.MAX_TOOL_CALLS:
            raise BudgetExceeded(
                "Tool call budget exceeded."
            )

        if self.elapsed >= Config.MAX_RUNTIME_SECONDS:
            raise BudgetExceeded(
                "Runtime budget exceeded."
            )

    def record_usage(self, response):

        usage = getattr(response, "usage", None)

        if usage:
            self.state.input_tokens += (
                getattr(usage, "input_tokens", 0) or 0
            )

            self.state.output_tokens += (
                getattr(usage, "output_tokens", 0) or 0
            )

    def summary(self):
        return {
            "duration": round(self.elapsed, 2),
            "iterations": self.state.iteration,
            "input_tokens": self.state.input_tokens,
            "output_tokens": self.state.output_tokens,
            "total_tokens": self.state.total_tokens,
            "tool_calls": self.state.tool_calls,
            "errors": self.state.errors,
        }
