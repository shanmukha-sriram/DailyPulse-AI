import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "dailypulse.db"


# Base score assigned to each category
CATEGORY_SCORES = {
    "LLMs": 30,
    "Agentic AI": 30,
    "AI Research": 28,
    "Machine Learning": 25,
    "Robotics": 20,
    "AI Tools": 20,
    "AI Business": 20,
    "General Technology": 10
}


# Keywords indicating potentially important developments
IMPACT_KEYWORDS = {
    "breakthrough": 10,
    "launch": 8,
    "released": 8,
    "announces": 7,
    "announced": 7,
    "innovation": 8,
    "revolutionary": 10,
    "major": 5,
    "research": 5,
    "open source": 7,
    "acquisition": 8,
    "funding": 5,
    "security": 7,
    "benchmark": 5,
    "reasoning": 7,
    "new model": 8
}


def calculate_importance(category, title, description, content):

    score = CATEGORY_SCORES.get(category, 10)

    text = f"{title} {description or ''} {content or ''}".lower()

    matched_keywords = []

    for keyword, points in IMPACT_KEYWORDS.items():

        if keyword in text:
            score += points
            matched_keywords.append(keyword)

    # Keep score within 0–100
    score = min(score, 100)

    if matched_keywords:
        reason = (
            f"Relevant category: {category}. "
            f"Impact signals: {', '.join(matched_keywords)}."
        )
    else:
        reason = f"Relevant category: {category}. No additional impact keywords found."

    return score, reason


def score_stored_articles():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, description, content, category
        FROM articles
        WHERE category IS NOT NULL
          AND importance_score IS NULL
    """)

    articles = cursor.fetchall()

    print("\nArticles to score:", len(articles))

    for article in articles:

        article_id, title, description, content, category = article

        score, reason = calculate_importance(
            category,
            title,
            description,
            content
        )

        cursor.execute("""
            UPDATE articles
            SET importance_score = ?,
                importance_reason = ?
            WHERE id = ?
        """, (score, reason, article_id))

        print("\nTitle:", title)
        print("Category:", category)
        print("Importance score:", score)

    connection.commit()
    connection.close()

    print("\nImportance scoring completed!")
    print("Total articles scored:", len(articles))