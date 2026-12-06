import asyncio
import sqlite3

from agents import Runner

from daily_agents.researcher_agent import researcher_agent
from daily_agents.analyst_agent import analyst_agent
from daily_agents.summarizer_agent import summarizer_agent

from tools.database import DB_PATH


async def main():

    # STEP 1: Retrieve the highest-scoring article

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

    # STEP 2: Researcher Agent

    print("\n========== RESEARCHER AGENT ==========")
    print("Researching:", title)

    research_result = await Runner.run(
        researcher_agent,
        article_input
    )

    research_report = research_result.final_output

    print("Research completed!")

    # STEP 3: Analyst Agent

    print("\n========== ANALYST AGENT ==========")

    analyst_input = f"""
    ORIGINAL ARTICLE:
    {title}

    RESEARCH REPORT:
    {research_report}
    """

    analysis_result = await Runner.run(
        analyst_agent,
        analyst_input
    )

    analysis_report = analysis_result.final_output

    print("Analysis completed!")

    # STEP 4: Summarizer Agent

    print("\n========== SUMMARIZER AGENT ==========")

    summarizer_input = f"""
    ORIGINAL ARTICLE:
    {title}

    RESEARCH REPORT:
    {research_report}

    ANALYSIS REPORT:
    {analysis_report}
    """

    summary_result = await Runner.run(
        summarizer_agent,
        summarizer_input
    )

    final_summary = summary_result.final_output

    print("\n========== FINAL NEWS SUMMARY ==========")
    print(final_summary)


if __name__ == "__main__":
    asyncio.run(main())