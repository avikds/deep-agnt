import time
from agentkit import APIError, RateLimitError, OverloadedError


def ask_with_backoff(
    llm, prompt, max_retries=5, base_delay=1.0,
    max_delay=30.0, jitter=None, sleep=time.sleep
):
    """Retry busy signals with capped, jittered exponential backoff."""

    delay = base_delay

    for attempt in range(max_retries + 1):
        try:
            return llm.ask(prompt)

        except (RateLimitError, OverloadedError):
            if attempt == max_retries:
                raise

            wait = min(delay, max_delay)

            if jitter is not None:
                wait *= 0.5 + 0.5 * jitter()

            sleep(wait)
            delay = min(delay * 2, max_delay)


def ask_all(llm, prompts, **kwargs):
    """Run every prompt, skipping bad requests and stopping on persistent busy errors."""

    results = []

    for prompt in prompts:
        try:
            result = ask_with_backoff(llm, prompt, **kwargs)
            results.append(result)

        except (RateLimitError, OverloadedError):
            raise

        except APIError:
            results.append(None)

    return results
