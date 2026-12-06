import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "dailypulse.db"


def select_top_news(limit=6):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            title,
            source,
            url,
            category,
            importance_score,
            importance_reason
        FROM articles
        WHERE category IS NOT NULL
          AND importance_score IS NOT NULL
        ORDER BY importance_score DESC, published_date DESC
        LIMIT ?
    """, (limit,))

    articles = cursor.fetchall()

    connection.close()

    print("\n========== TOP NEWS SELECTION ==========")

    for index, article in enumerate(articles, start=1):

        print(f"\n{index}. {article[1]}")
        print("Source:", article[2])
        print("Category:", article[4])
        print("Importance Score:", f"{article[5]}/100")
        print("Reason:", article[6])
        print("URL:", article[3])

    print("\nTotal selected articles:", len(articles))

    return articles