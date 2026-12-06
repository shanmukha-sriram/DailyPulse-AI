import asyncio
import time


class RequestPacer:

    def __init__(self, min_interval_seconds=1.0):

        self.min_interval_seconds = min_interval_seconds
        self.last_request_time = None
        self.lock = asyncio.Lock()

    async def wait(self):

        async with self.lock:

            if self.last_request_time is not None:

                elapsed = time.monotonic() - self.last_request_time

                remaining = self.min_interval_seconds - elapsed

                if remaining > 0:

                    print(
                        f"Request pacing: waiting "
                        f"{remaining:.2f} seconds..."
                    )

                    await asyncio.sleep(remaining)

            self.last_request_time = time.monotonic()