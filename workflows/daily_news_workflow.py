from agents import Runner
import logging
import html
from daily_agents.researcher_agent import researcher_agent
from daily_agents.analyst_agent import analyst_agent
from daily_agents.summarizer_agent import summarizer_agent
from tools.api_retry import retry_api_call
import sqlite3
from tools.request_pacing import RequestPacer
from tools.database import DB_PATH, save_article_reports, log_api_error
from tools.telegram_bot import send_telegram_message


# ==========================================
# PROVIDER REQUEST PACING
# ==========================================

groq_pacer = RequestPacer(min_interval_seconds=1.0)

openrouter_pacer = RequestPacer(min_interval_seconds=1.0)

logger = logging.getLogger(__name__)


async def generate_news_digest(article):

    title = article["title"]

    print("\n======================================")
    print("PROCESSING NEWS:", title)
    print("======================================")

    # STEP 1: RESEARCHER AGENT

    print("\n[1/3] Running Researcher Agent...")

    article_input = f"""
    TITLE:
    {title}

    SOURCE:
    {article["source"]}

    ORIGINAL ARTICLE URL:
    {article["url"]}

    CATEGORY:
    {article["category"]}

    IMPORTANCE SCORE:
    {article["importance_score"]}/100

    DESCRIPTION:
    {article["description"] or "Not available"}

    ARTICLE CONTENT:
    {(article["content"] or "Not available")[:5000]}
    """

    research_result = await run_agent_with_retry(
        pacer=groq_pacer,
        agent=researcher_agent,
        agent_input=article_input,
        article_id=article["id"],
        agent_name="Researcher",
        provider="Groq"
    )

    research_report = research_result.final_output

    print("Research completed!")

    # STEP 2: ANALYST AGENT

    print("\n[2/3] Running Analyst Agent...")

    analyst_input = f"""
    ORIGINAL ARTICLE:
    {title}

    RESEARCH REPORT:
    {research_report}
    """

    analysis_result = await run_agent_with_retry(
        pacer=openrouter_pacer,
        agent=analyst_agent,
        agent_input=analyst_input,
        article_id=article["id"],
        agent_name="Analyst",
        provider="OpenRouter"
    )

    analysis_report = analysis_result.final_output

    print("Analysis completed!")

    # STEP 3: SUMMARIZER AGENT

    print("\n[3/3] Running Summarizer Agent...")

    summarizer_input = f"""
    ORIGINAL ARTICLE:
    {title}

    RESEARCH REPORT:
    {research_report}

    ANALYSIS REPORT:
    {analysis_report}
    """

    summary_result = await run_agent_with_retry(
        pacer=openrouter_pacer,
        agent=summarizer_agent,
        agent_input=summarizer_input,
        article_id=article["id"],
        agent_name="Summarizer",
        provider="OpenRouter"
    )

    news_summary = summary_result.final_output

    print("Summary completed!")

    print("\nAll three agents completed successfully!")

    return {
        "article_id": article["id"],
        "title": title,
        "source": article["source"],
        "url": article["url"],
        "category": article["category"],
        "importance_score": article["importance_score"],
        "research_report": research_report,
        "analysis_report": analysis_report,
        "news_summary": news_summary,

        # Keep this temporarily for database compatibility.
        "final_news": news_summary
    }


async def process_top_articles(limit=6):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            a.id,
            a.title,
            a.source,
            a.url,
            a.description,
            a.content,
            a.category,
            a.importance_score
        FROM articles a
        LEFT JOIN article_reports r ON a.id = r.article_id
        WHERE a.category IS NOT NULL
          AND a.importance_score IS NOT NULL
          AND a.duplicate_of IS NULL
          AND r.article_id IS NULL
        ORDER BY a.importance_score DESC, a.published_date DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()

    connection.close()

    print("\n========== DAILY PULSE BATCH PROCESSING ==========")
    print("Total articles selected:", len(rows))

    successful_count = 0
    failed_count = 0
    successful_reports = []

    for index, row in enumerate(rows, start=1):

        article = {
            "id": row[0],
            "title": row[1],
            "source": row[2],
            "url": row[3],
            "description": row[4],
            "content": row[5],
            "category": row[6],
            "importance_score": row[7]
        }

        print(f"\n\n========== ARTICLE {index}/{len(rows)} ==========")

        try:

            # Run Researcher, Analyst and Summarizer
            result = await generate_news_digest(article)

            # Save generated reports
            save_article_reports(
                article_id=result["article_id"],
                research_report=result["research_report"],
                analysis_report=result["analysis_report"],
                news_summary=result["news_summary"],
                final_news=result["final_news"]
            )

            successful_count += 1
            successful_reports.append(result)

            print("\nArticle processed successfully!")

        except Exception as error:

            failed_count += 1

            print("\nArticle processing failed!")
            print("Article:", article["title"])
            print("Error:", str(error))

            continue

    print("\n========== BATCH PROCESSING SUMMARY ==========")
    print("Total articles:", len(rows))
    print("Successfully processed:", successful_count)
    print("Failed:", failed_count)


    # ==========================================
    # SEND DAILY DIGEST TO TELEGRAM
    # ==========================================

    if successful_reports:

        telegram_message = "📰 <b>DAILY PULSE AI — NEWS DIGEST</b>\n\n"

        telegram_message += (
            f"Articles processed: {successful_count}\n\n"
        )

        for index, report in enumerate(successful_reports, start=1):

            safe_title = html.escape(str(report["title"]))

            safe_source = html.escape(str(report["source"]))

            safe_summary = html.escape(str(report["news_summary"]))

            telegram_message += (
                f"━━━━━━━━━━━━━━━━━━\n"
                f"{index}. <b>{safe_title}</b>\n"
                f"Source: {safe_source}\n"
            )

            if report.get("url"):

                safe_url = html.escape(str(report["url"]), quote=True)

                telegram_message += (
                    f'<a href="{safe_url}">Read original article</a>\n'
                )

            telegram_message += (
                f"\n{safe_summary}\n\n"
            )

        try:

            send_telegram_message(telegram_message)

            print("\nDaily digest delivered to Telegram!")

            logger.info("Daily Digest delivered to Telegram successfully")

        except Exception as error:

            print("\nTelegram delivery failed!")
            print("Error:", str(error))

            logger.exception("Telegram digest delivery failed")

    else:

        print("\nNo successful reports available to send.")


async def paced_runner_run(pacer, agent, agent_input):

    await pacer.wait()

    return await Runner.run(
        agent,
        agent_input
    )


# ==========================================
# AGENT EXECUTION WITH ERROR LOGGING
# ==========================================

async def run_agent_with_retry(
    pacer,
    agent,
    agent_input,
    article_id,
    agent_name,
    provider
):

    try:

        return await retry_api_call(
            paced_runner_run,
            pacer,
            agent,
            agent_input
        )

    except Exception as error:

        print(f"\n{agent_name} failed after retries!")

        try:

            log_api_error(
                article_id=article_id,
                agent_name=agent_name,
                provider=provider,
                error_type=type(error).__name__,
                error_message=str(error)
            )

        except Exception as logging_error:

            print("Could not save API error:", logging_error)

        raise