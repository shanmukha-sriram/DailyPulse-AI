import asyncio

from unittest.mock import patch

from tools.request_pacing import RequestPacer


# ==========================================
# TEST VARIABLES
# ==========================================

wait_times = []


# ==========================================
# SIMULATE WAITING
# ==========================================

async def fake_sleep(seconds):

    wait_times.append(round(seconds, 2))

    print(f"Simulated waiting: {seconds:.2f} seconds")


# ==========================================
# MAIN TEST FUNCTION
# ==========================================

async def main():

    print("\n========== REQUEST PACING TEST ==========")

    groq_pacer = RequestPacer(min_interval_seconds=1.0)

    openrouter_pacer = RequestPacer(min_interval_seconds=1.0)

    # Simulate timestamps:
    # Groq first request:       100.0
    # OpenRouter first request: 200.0
    # Groq second request:      100.2
    # OpenRouter second request: 200.2

    simulated_times = [
        100.0,
        200.0,
        100.2,
        100.2,
        200.2,
        200.2
    ]

    with patch(
        "tools.request_pacing.time.monotonic",
        side_effect=simulated_times
    ), patch(
        "tools.request_pacing.asyncio.sleep",
        new=fake_sleep
    ):

        # TEST 1: FIRST GROQ REQUEST

        print("\nTEST 1: First Groq request")

        await groq_pacer.wait()

        print("First Groq request: No waiting required.")


        # TEST 2: FIRST OPENROUTER REQUEST

        print("\nTEST 2: First OpenRouter request")

        await openrouter_pacer.wait()

        print("First OpenRouter request: No waiting required.")


        # TEST 3: SECOND GROQ REQUEST

        print("\nTEST 3: Second Groq request")

        await groq_pacer.wait()

        print("Second Groq request: Pacing applied.")


        # TEST 4: SECOND OPENROUTER REQUEST

        print("\nTEST 4: Second OpenRouter request")

        await openrouter_pacer.wait()

        print("Second OpenRouter request: Pacing applied.")


    # ======================================
    # VERIFY RESULTS
    # ======================================

    print("\n========== TEST RESULTS ==========")

    print("Waiting times:", wait_times)

    assert wait_times == [0.8, 0.8]

    print("\nTEST 1 PASSED!")
    print("TEST 2 PASSED!")
    print("TEST 3 PASSED!")
    print("TEST 4 PASSED!")

    print("\n================================")
    print("ALL FOUR PACING TESTS PASSED!")
    print("================================")


if __name__ == "__main__":

    asyncio.run(main())