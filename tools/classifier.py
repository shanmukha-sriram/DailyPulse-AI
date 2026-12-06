import os

from dotenv import load_dotenv
from groq import Groq
import sqlite3
from pathlib import Path

from tools.duplicate_detector import BASE_DIR

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# Model
MODEL = "openai/gpt-oss-120b"


# Available categories
CATEGORIES = [

    "LLMs",
    "Agentic AI",
    "Machine Learning",
    "AI Research",
    "Robotics",
    "AI Tools",
    "AI Business",
    "General Technology"

]


def classify_article(title, description, content):

    prompt = f"""

    You are an expert AI and technology news classifier.

    Classify the given news article into exactly ONE
    of the following categories:

    {CATEGORIES}

    Article Title:
    {title}

    Article Description:
    {description}

    Article Content:
    {content[:2500] if content else "Not available"}

    Instructions:

    1. Understand the article's actual topic.
    2. Select the most relevant category.
    3. Do not invent a new category.
    4. Return only the category name.
    5. Do not provide explanations.

    """

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=[

                {
                    "role": "user",
                    "content": prompt
                }

            ],

            temperature=0

        )

        category = response.choices[0].message.content.strip()

        # Validate model output
        if category not in CATEGORIES:

            print("Invalid category returned:", category)

            return "General Technology"

        return category

    except Exception as e:

        print("Classification error:", e)

        return None


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "dailypulse.db"


def classify_stored_articles(limit=10):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Fetch articles that haven't been classified yet
    cursor.execute("""
        SELECT id, title, description, content
        FROM articles
        WHERE category IS NULL
        LIMIT ?
    """, (limit,))

    articles = cursor.fetchall()

    print("\nTotal articles to classify:", len(articles))

    classified_count = 0
    failed_count = 0

    for article in articles:

        article_id, title, description, content = article

        print("\nClassifying:", title)

        category = classify_article(
            title,
            description,
            content
        )

        if category:

            cursor.execute("""
                UPDATE articles
                SET category = ?
                WHERE id = ?
            """, (category, article_id))

            classified_count += 1

            print("Predicted category:", category)

        else:
            failed_count += 1
            print("Classification failed!")

    connection.commit()
    connection.close()

    print("\n========== CLASSIFICATION SUMMARY ==========")
    print("Successfully classified:", classified_count)
    print("Failed classifications:", failed_count)