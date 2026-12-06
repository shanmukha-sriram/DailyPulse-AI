import asyncio

from agents import Agent, Runner
from config.llm_config import model


# Create our first agent
news_agent = Agent(
    name="DailyPulse Assistant",

    instructions="""
    You are an AI and technology news assistant.

    Your responsibility is to understand AI and
    technology developments.

    Explain news clearly and accurately.
    Avoid inventing facts.
    """,

    model=model
)


async def main():

    result = await Runner.run(
        news_agent,
        "Explain what Agentic AI is in three simple sentences."
    )

    print("\n========== AGENT RESPONSE ==========")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())