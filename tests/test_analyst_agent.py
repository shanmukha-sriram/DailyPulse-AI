import asyncio
import sqlite3

from agents import Runner

from daily_agents.researcher_agent import researcher_agent
from daily_agents.analyst_agent import analyst_agent

from tools.database import DB_PATH


async def main():

    # Step 1: Retrieve the highest-scoring article
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT title, source, description, content,
               category, importance_score
        FROM articles
        WHERE category IS NOT NULL
          AND importance_score IS NOT NULL
        ORDER BY importance_score DESC
        LIMIT 1
    """)

    article = cursor.fetchone()

    connection.close()

    if article is None:
        print("No articles available!")
        return

    title, source, description, content, category, score = article

    article_input = f"""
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

    # Step 2: Run Researcher Agent
    print("\n========== RESEARCHER AGENT ==========")
    print("Researching:", title)

    research_result = await Runner.run(
        researcher_agent,
        article_input
    )

    research_report = research_result.final_output

    print("\nResearch report generated successfully!")

    # Step 3: Pass research report to Analyst Agent
    print("\n========== ANALYST AGENT ==========")

    analyst_input = f"""
    Analyze the following research report.

    ORIGINAL ARTICLE TITLE:
    {title}

    RESEARCH REPORT:
    {research_report}
    """

    analysis_result = await Runner.run(
        analyst_agent,
        analyst_input
    )

    print("\n========== ANALYSIS REPORT ==========")
    print(analysis_result.final_output)


if __name__ == "__main__":
    asyncio.run(main())