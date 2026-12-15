
import time

from openai import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
)

from harness.config import Config


class RetryPolicy:

    def __init__(self):
        self.max_retries = Config.MAX_RETRIES
        self.base_delay = Config.RETRY_BASE_DELAY

    @staticmethod
    def is_retryable(error):

        if isinstance(
            error,
            (APIConnectionError, APITimeoutError),
        ):
            return True

        if isinstance(error, APIStatusError):

            body = getattr(error, "body", None)

            if "insufficient_quota" in str(body):
                return False

            return error.status_code in {
                408, 429, 500, 502, 503, 504
            }

        return False

    def execute(
        self,
        function,
        *args,
        on_retry=None,
        before_attempt=None,
        **kwargs,
    ):
        for attempt in range(self.max_retries + 1):

            if before_attempt:
                before_attempt()

            try:
                return function(*args, **kwargs)

            except Exception as error:

                if (
                    attempt >= self.max_retries
                    or not self.is_retryable(error)
                ):
                    raise

                delay = self.base_delay * (2 ** attempt)

                if on_retry:
                    on_retry(error, attempt + 1)

                print(
                    f"[Retry {attempt + 1}/"
                    f"{self.max_retries}] "
                    f"Waiting {delay}s..."
                )

                time.sleep(delay)
