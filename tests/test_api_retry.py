
import asyncio
import httpx

from unittest.mock import patch
from openai import RateLimitError, AuthenticationError

from tools.api_retry import retry_api_call


# ==========================================
# TEST VARIABLES
# ==========================================

attempt_count = 0
failure_attempt_count = 0
auth_attempt_count = 0
retry_after_attempts = 0

wait_times = []


# ==========================================
# TEST 1: FAIL TWICE, THEN SUCCEED
# ==========================================

async def fake_api_call():

    global attempt_count

    attempt_count += 1

    print(f"API attempt: {attempt_count}")

    if attempt_count < 3:

        response = httpx.Response(
            429,
            request=httpx.Request("POST", "https://example.com")
        )

        raise RateLimitError(
            "Rate limit exceeded",
            response=response,
            body={"error": {"message": "Rate limit exceeded"}}
        )

    return "API request successful!"


# ==========================================
# SIMULATE WAITING
# ==========================================

async def fake_sleep(seconds):

    wait_times.append(seconds)

    print(f"Simulated waiting: {seconds} seconds")


# ==========================================
# TEST 2: ALL ATTEMPTS FAIL
# ==========================================

async def always_fail():

    global failure_attempt_count

    failure_attempt_count += 1

    print(f"API attempt: {failure_attempt_count}")

    response = httpx.Response(
        429,
        request=httpx.Request("POST", "https://example.com")
    )

    raise RateLimitError(
        "Rate limit exceeded",
        response=response,
        body={"error": {"message": "Rate limit exceeded"}}
    )


# ==========================================
# TEST 3: AUTHENTICATION ERROR
# ==========================================

async def authentication_fail():

    global auth_attempt_count

    auth_attempt_count += 1

    response = httpx.Response(
        401,
        request=httpx.Request("POST", "https://example.com")
    )

    raise AuthenticationError(
        "Invalid API key",
        response=response,
        body={"error": {"message": "Invalid API key"}}
    )


# ==========================================
# TEST 4: RETRY-AFTER HEADER
# ==========================================

async def retry_after_api_call():

    global retry_after_attempts

    retry_after_attempts += 1

    print(f"API attempt: {retry_after_attempts}")

    if retry_after_attempts == 1:

        response = httpx.Response(
            429,
            headers={"Retry-After": "10"},
            request=httpx.Request("POST", "https://example.com")
        )

        raise RateLimitError(
            "Rate limit exceeded",
            response=response,
            body={"error": {"message": "Rate limit exceeded"}}
        )

    return "Request successful after Retry-After!"


# ==========================================
# MAIN TEST FUNCTION
# ==========================================

async def main():

    global failure_attempt_count

    # TEST 1: RETRY SUCCESS

    print("\n========== TEST 1: RETRY SUCCESS ==========")

    with patch("tools.api_retry.asyncio.sleep", new=fake_sleep):

        result = await retry_api_call(
            fake_api_call,
            max_attempts=3,
            base_delay=2
        )

    print("\nFinal result:", result)
    print("Total attempts:", attempt_count)
    print("Waiting times:", wait_times)

    assert result == "API request successful!"
    assert attempt_count == 3
    assert wait_times == [2, 4]

    print("TEST 1 PASSED!")


    # TEST 2: RETRY LIMIT

    print("\n========== TEST 2: RETRY LIMIT ==========")

    failure_attempt_count = 0
    wait_times.clear()

    with patch("tools.api_retry.asyncio.sleep", new=fake_sleep):

        try:

            await retry_api_call(
                always_fail,
                max_attempts=3,
                base_delay=2
            )

        except RateLimitError:

            print("\nAll retry attempts exhausted!")

    assert failure_attempt_count == 3
    assert wait_times == [2, 4]

    print("Total attempts:", failure_attempt_count)
    print("Waiting times:", wait_times)
    print("TEST 2 PASSED!")


    # TEST 3: AUTHENTICATION ERROR

    print("\n========== TEST 3: AUTHENTICATION ERROR ==========")

    try:

        await retry_api_call(authentication_fail)

    except AuthenticationError:

        print("Authentication error detected!")
        print("Retry skipped.")

    assert auth_attempt_count == 1

    print("Total attempts:", auth_attempt_count)
    print("TEST 3 PASSED!")


    # TEST 4: RETRY-AFTER HEADER

    print("\n========== TEST 4: RETRY-AFTER HEADER ==========")

    wait_times.clear()

    with patch("tools.api_retry.asyncio.sleep", new=fake_sleep):

        result = await retry_api_call(
            retry_after_api_call,
            max_attempts=2,
            base_delay=2
        )

    print("\nFinal result:", result)
    print("Waiting times:", wait_times)

    assert result == "Request successful after Retry-After!"
    assert retry_after_attempts == 2
    assert wait_times == [10.0]

    print("TEST 4 PASSED!")


    # FINAL RESULT

    print("\n================================")
    print("ALL FOUR TESTS PASSED!")
    print("================================")


if __name__ == "__main__":

    asyncio.run(main())
