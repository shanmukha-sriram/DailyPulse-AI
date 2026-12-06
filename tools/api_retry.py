import asyncio

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from openai import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    RateLimitError,
    InternalServerError
)


def get_retry_after(error):

    """Extract retry delay from API response headers."""

    if not isinstance(error, APIStatusError):
        return None

    headers = error.response.headers

    # Check Retry-After in seconds.

    retry_after = headers.get("retry-after")

    if retry_after:

        try:
            return max(0, float(retry_after))

        except ValueError:

            # Retry-After can also contain an HTTP date.

            try:
                retry_date = parsedate_to_datetime(retry_after)

                if retry_date.tzinfo is None:
                    retry_date = retry_date.replace(
                        tzinfo=timezone.utc
                    )

                delay = (
                    retry_date - datetime.now(timezone.utc)
                ).total_seconds()

                return max(0, delay)

            except (ValueError, TypeError, OverflowError):
                pass

    # Check Retry-After-Ms in milliseconds.

    retry_after_ms = headers.get("retry-after-ms")

    if retry_after_ms:

        try:
            return max(0, float(retry_after_ms) / 1000)

        except ValueError:
            pass

    return None


async def retry_api_call(
    func,
    *args,
    max_attempts=3,
    base_delay=2,
    **kwargs
):

    """
    Retry temporary API failures using exponential backoff
    and provider-specified Retry-After instructions.
    """

    for attempt in range(1, max_attempts + 1):

        try:

            return await func(*args, **kwargs)

        except Exception as error:

            retryable = isinstance(
                error,
                (
                    RateLimitError,
                    APIConnectionError,
                    APITimeoutError,
                    InternalServerError
                )
            )

            if isinstance(error, APIStatusError):

                retryable = (
                    error.status_code in (408, 409, 429)
                    or error.status_code >= 500
                )

            # Do not retry insufficient quota errors.

            error_body = getattr(error, "body", None)

            if isinstance(error_body, dict):

                error_details = error_body.get("error", {})

                if isinstance(error_details, dict):

                    if error_details.get("code") == "insufficient_quota":
                        retryable = False

            if not retryable:
                raise

            if attempt == max_attempts:
                raise

            # First check the provider's Retry-After instruction.

            delay = get_retry_after(error)

            if delay is not None:

                print(
                    f"\nProvider requested waiting: {delay:.2f} seconds"
                )

            else:

                # Otherwise use exponential backoff.

                delay = base_delay * (2 ** (attempt - 1))

                print(
                    "\nUsing exponential backoff."
                )

            print(
                f"API request failed: {type(error).__name__}"
            )

            print(
                f"Retry attempt {attempt + 1}/{max_attempts} "
                f"in {delay:.2f} seconds..."
            )

            await asyncio.sleep(delay)