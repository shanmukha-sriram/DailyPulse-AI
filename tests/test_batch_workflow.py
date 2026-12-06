import asyncio

from workflows.daily_news_workflow import process_top_articles


async def main():

    await process_top_articles(limit=3)


if __name__ == "__main__":
    asyncio.run(main())