
import json

from harness.config import Config


class ContextLimitExceeded(Exception):
    pass


class ContextManager:

    MAX_TOOL_OUTPUT = 8000

    def __init__(self):
        self.max_chars = Config.MAX_CONTEXT_CHARS

    @staticmethod
    def normalize(message):

        if hasattr(message, "model_dump"):
            return message.model_dump(
                mode="json",
                exclude_none=True,
            )

        return message

    def size(self, messages):

        normalized = [
            self.normalize(message)
            for message in messages
        ]

        return len(
            json.dumps(
                normalized,
                ensure_ascii=False,
            )
        )

    def check(self, messages):

        size = self.size(messages)

        if size > self.max_chars:
            raise ContextLimitExceeded(
                f"Context limit exceeded: "
                f"{size}/{self.max_chars} characters."
            )

        return messages

    def truncate_output(self, output):

        text = str(output)

        if len(text) <= self.MAX_TOOL_OUTPUT:
            return text

        marker = "\n[... output truncated ...]\n"

        available = self.MAX_TOOL_OUTPUT - len(marker)

        head = available // 2
        tail = available - head

        return text[:head] + marker + text[-tail:]
