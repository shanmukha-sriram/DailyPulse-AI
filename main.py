import json
import asyncio
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from pathlib import Path

from tools.news_fetcher import fetch_news
from tools.article_extractor import extract_article_content

from tools.database import (
    init_db,
    add_category_column,
    add_importance_columns,
    create_reports_table,
    add_duplicate_column,
    insert_articles
)

from tools.duplicate_detector import detect_duplicates
from tools.classifier import classify_stored_articles
from tools.importance_scorer import score_stored_articles

from workflows.daily_news_workflow import process_top_articles


# ==========================================
# APPLICATION LOGGING
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "dailypulse.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)


# ==========================================
# DAILY NEWS PIPELINE
# ==========================================

def run_daily_pipeline():

    print("\n========== DAILY PULSE AI STARTED ==========")

    logger.info("DailyPulse AI pipeline started.")

    try:

        # STEP 1: Initialize database

        init_db()
        add_category_column()
        add_importance_columns()
        create_reports_table()
        add_duplicate_column()

        logger.info("Database initialization completed.")

        # STEP 2: Fetch RSS news

        articles = fetch_news()

        print("\nTotal RSS articles fetched:", len(articles))

        logger.info("Fetched %s RSS articles.", len(articles))

        # STEP 3: Extract article content

        for index, article in enumerate(articles, start=1):

            print(f"\nExtracting article {index}/{len(articles)}")

            content = extract_article_content(article["url"])

            article["content"] = content

        logger.info("Article content extraction completed.")

        # STEP 4: Save articles to JSON

        output_file = BASE_DIR / "database" / "collected_articles.json"

        with open(output_file, "w", encoding="utf-8") as file:

            json.dump(
                articles,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nArticles saved to JSON!")

        logger.info("Articles saved to JSON.")

        # STEP 5: Insert articles into SQLite

        insert_articles()

        logger.info("Articles inserted into the database.")

        # STEP 6: Detect similar articles

        # STEP 7: Classify unclassified articles

        classify_stored_articles(limit=10)

        # STEP 8: Calculate importance scores

        score_stored_articles()

        logger.info(
            "Article classification and importance scoring completed."
        )

        # STEP 9: Detect duplicate articles

        detect_duplicates()

        logger.info("Duplicate detection completed.")

        # STEP 10: Process top 6 unprocessed articles

        asyncio.run(process_top_articles(limit=6))

        logger.info("Daily news workflow completed.")

        print("\n========== DAILY PULSE AI COMPLETED ==========")

        logger.info("DailyPulse AI pipeline completed successfully.")

    except Exception:

        logger.exception("DailyPulse AI pipeline failed.")

        raise


# ==========================================
# DAILY SCHEDULER
# ==========================================

if __name__ == "__main__":

    scheduler = BlockingScheduler(
        timezone="Asia/Kolkata"
    )

    scheduler.add_job(
        run_daily_pipeline,
        trigger="cron",
        hour=8,
        minute=0,
        id="daily_news_pipeline",
        max_instances=1,
        coalesce=True
    )

    print("\nDailyPulse AI Scheduler Started!")
    print("Next scheduled execution: 8:00 AM IST daily")

    logger.info("DailyPulse AI scheduler started.")

    scheduler.start()