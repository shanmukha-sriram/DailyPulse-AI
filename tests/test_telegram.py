import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

payload = {
    "chat_id": CHAT_ID,
    "text": "Hello! DailyPulse AI is successfully connected to Telegram! 🚀"
}

response = requests.post(url, json=payload)

if response.status_code == 200:
    print("Telegram message sent successfully!")
else:
    print("Failed to send Telegram message:", response.text)