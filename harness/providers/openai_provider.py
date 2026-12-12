from openai import OpenAI
from harness.config import Config


class OpenAIProvider:

    def __init__(self):
        self.client = OpenAI(
            base_url="http://localhost:11434/v1/",
            api_key="ollama",
            timeout=300.0,
            max_retries=0,
        )

        self.model = "devharness-model:latest"

    def generate(self, messages, tools=None):
        response = self.client.responses.create(
            model=self.model,
            input=messages,
            tools=tools or [],
            reasoning={"effort": "none"},
            temperature=0.1,
            max_output_tokens=Config.MAX_OUTPUT_TOKENS,
            store=False,
        )

        if response.status == "incomplete":
            raise RuntimeError(
                f"Incomplete model response: "
                f"{response.incomplete_details}"
            )

        return response