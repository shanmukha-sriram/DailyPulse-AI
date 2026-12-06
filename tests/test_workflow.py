import asyncio

from workflows.daily_news_workflow import process_top_articles
from tools.database import create_reports_table


async def main():

    print("\n======================================")
    print("       DAILY PULSE AI")
    print("       TOP 6 NEWS PROCESSING")
    print("======================================")

    create_reports_table()

    await process_top_articles(limit=6)


if __name__ == "__main__":
    asyncio.run(main())