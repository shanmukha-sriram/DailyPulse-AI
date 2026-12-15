import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")


def send_telegram_message(message):

    if not BOT_TOKEN or not CHAT_ID or not CHANNEL_ID:
        raise ValueError("Telegram credentials are missing.")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    destinations = [CHAT_ID, CHANNEL_ID]

    # Split long digests into smaller messages.
    chunks = []
    current_chunk = ""

    for line in message.split("\n"):

        if len(current_chunk) + len(line) + 1 > 4000:

            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = line

        else:

            current_chunk += ("\n" if current_chunk else "") + line

    if current_chunk:
        chunks.append(current_chunk)

    # Send every chunk to both destinations.
    for destination in destinations:

        for chunk in chunks:

            response = requests.post(
                url,
                json={
                    "chat_id": destination,
                    "text": chunk,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True
                },
                timeout=30
            )

            response.raise_for_status()

            result = response.json()

            if not result.get("ok"):
                raise RuntimeError(
                    f"Telegram API error: {result}"
                )

    print(
        f"Telegram digest sent to {len(destinations)} destinations "
        f"({len(chunks)} messages each)."
    )