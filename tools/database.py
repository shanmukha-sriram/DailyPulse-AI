import sqlite3

import json

from pathlib import Path


# Get the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define database location
DB_PATH = BASE_DIR / "database" / "dailypulse.db"


# Initialize database
def init_db():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS articles (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            title TEXT NOT NULL,

            source TEXT NOT NULL,

            url TEXT NOT NULL UNIQUE,

            published_date TEXT,

            author TEXT,

            description TEXT,

            content TEXT,

            collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )

    """)

    connection.commit()

    connection.close()

    print("SQLite database initialized successfully!")


# Insert articles from JSON into SQLite
def insert_articles():

    json_path = BASE_DIR / "database" / "collected_articles.json"

    with open(json_path, "r", encoding="utf-8") as file:

        articles = json.load(file)

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    inserted_count = 0

    skipped_count = 0

    for article in articles:

        try:

            cursor.execute("""

                INSERT INTO articles (

                    title,
                    source,
                    url,
                    published_date,
                    author,
                    description,
                    content

                )

                VALUES (?, ?, ?, ?, ?, ?, ?)

            """, (

                article.get("title"),
                article.get("source"),
                article.get("url"),
                article.get("published_date"),
                article.get("author"),
                article.get("description"),
                article.get("content")

            ))

            inserted_count += 1

        except sqlite3.IntegrityError:

            skipped_count += 1

    connection.commit()

    connection.close()

    print("\n========== DATABASE INSERTION ==========")

    print("Total articles in JSON:", len(articles))

    print("New articles inserted:", inserted_count)

    print("Duplicate articles skipped:", skipped_count)


# Retrieve all articles
def get_all_articles():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM articles")

    articles = cursor.fetchall()

    connection.close()

    return articles

def add_category_column():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Check whether the category column already exists
    cursor.execute("PRAGMA table_info(articles)")
    columns = [column[1] for column in cursor.fetchall()]

    if "category" not in columns:
        cursor.execute("""
            ALTER TABLE articles
            ADD COLUMN category TEXT
        """)
        print("Category column added successfully!")
    else:
        print("Category column already exists!")

    connection.commit()
    connection.close()

def add_importance_columns():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(articles)")
    columns = [column[1] for column in cursor.fetchall()]

    if "importance_score" not in columns:
        cursor.execute("""
            ALTER TABLE articles
            ADD COLUMN importance_score INTEGER
        """)

    if "importance_reason" not in columns:
        cursor.execute("""
            ALTER TABLE articles
            ADD COLUMN importance_reason TEXT
        """)

    connection.commit()
    connection.close()

    print("Importance columns added successfully!")


def create_reports_table():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS article_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            article_id INTEGER NOT NULL UNIQUE,

            research_report TEXT,
            analysis_report TEXT,
            news_summary TEXT,
            final_news TEXT,

            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (article_id) REFERENCES articles(id)
        )
    """)

    connection.commit()
    connection.close()

    print("Article reports table created successfully!")


def save_article_reports(
    article_id,
    research_report,
    analysis_report,
    news_summary,
    final_news
):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO article_reports (
            article_id,
            research_report,
            analysis_report,
            news_summary,
            final_news
        )
        VALUES (?, ?, ?, ?, ?)

        ON CONFLICT(article_id)
        DO UPDATE SET

            research_report = excluded.research_report,
            analysis_report = excluded.analysis_report,
            news_summary = excluded.news_summary,
            final_news = excluded.final_news,

            processed_at = CURRENT_TIMESTAMP
    """, (
        article_id,
        research_report,
        analysis_report,
        news_summary,
        final_news
    ))

    connection.commit()
    connection.close()

    print("AI reports saved successfully!")


# ==========================================
# API ERROR LOGGING
# ==========================================

def log_api_error(
    article_id,
    agent_name,
    provider,
    error_type,
    error_message
):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Create error logging table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS api_errors (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            article_id INTEGER,

            agent_name TEXT NOT NULL,

            provider TEXT NOT NULL,

            error_type TEXT NOT NULL,

            error_message TEXT,

            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (article_id) REFERENCES articles(id)
        )
    """)

    # Insert error details
    cursor.execute("""
        INSERT INTO api_errors (
            article_id,
            agent_name,
            provider,
            error_type,
            error_message
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        article_id,
        agent_name,
        provider,
        error_type,
        error_message
    ))

    connection.commit()
    connection.close()

    print("API error saved to database!")


def add_duplicate_column():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(articles)")
    columns = [column[1] for column in cursor.fetchall()]

    if "duplicate_of" not in columns:

        cursor.execute("""
            ALTER TABLE articles
            ADD COLUMN duplicate_of INTEGER
        """)

        print("Duplicate tracking column added successfully!")

    else:

        print("Duplicate tracking column already exists!")

    connection.commit()
    connection.close()