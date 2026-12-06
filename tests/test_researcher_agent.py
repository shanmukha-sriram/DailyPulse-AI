import asyncio
import sqlite3

from agents import Runner
from daily_agents.researcher_agent import researcher_agent
from tools.database import DB_PATH


async def main():

    # Connect to SQLite
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Retrieve the highest-scoring article
    cursor.execute("""
        SELECT
            title,
            source,
            description,
            content,
            category,
            importance_score
        FROM articles
        WHERE category IS NOT NULL
          AND importance_score IS NOT NULL
        ORDER BY importance_score DESC
        LIMIT 1
    """)

    article = cursor.fetchone()

    connection.close()

    if article is None:
        print("No classified articles available!")
        return

    title, source, description, content, category, score = article

    # Prepare article information
    article_input = f"""
    Analyze the following news article.

    TITLE:
    {title}

    SOURCE:
    {source}

    CATEGORY:
    {category}

    IMPORTANCE SCORE:
    {score}/100

    DESCRIPTION:
    {description or "Not available"}

    ARTICLE CONTENT:
    {(content or "Not available")[:5000]}
    """

    print("\n========== RESEARCHER AGENT ==========")
    print("Researching:", title)

    # Execute the Researcher Agent
    result = await Runner.run(
        researcher_agent,
        article_input
    )

    print("\n========== RESEARCH REPORT ==========")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())