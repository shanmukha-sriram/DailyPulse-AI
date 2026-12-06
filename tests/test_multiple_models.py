import asyncio

from agents import Agent, Runner

from config.llm_config import (
    researcher_model,
    analyst_model,
    summarizer_model
)


async def check_model(agent_name, model):

    print(f"\nTesting {agent_name}...")
    
    agent = Agent(
        name=agent_name,
        instructions="You are a helpful AI assistant. Answer briefly.",
        model=model
    )

    try:
        result = await Runner.run(
            agent,
            "Explain artificial intelligence in two sentences."
        )

        print(f"{agent_name}: SUCCESS")
        print("Response:", result.final_output[:300])

        return True

    except Exception as error:

        print(f"{agent_name}: FAILED")
        print("Error:", str(error))

        return False


async def main():

    print("\n========== DAILY PULSE MODEL TESTING ==========")

    models = [
        ("Researcher - Groq GPT-OSS 120B", researcher_model),
        ("Analyst - Nemotron nano-omni-30B-A3B-Reasoning", analyst_model),
        ("Summarizer - Nemotron 3.5 Lightning", summarizer_model)
    ]

    successful = 0
    failed = 0

    for agent_name, model in models:

        result = await check_model(agent_name, model)

        if result:
            successful += 1
        else:
            failed += 1

    print("\n========== TEST SUMMARY ==========")
    print("Successful:", successful)
    print("Failed:", failed)
    print("Total:", len(models))


if __name__ == "__main__":
    asyncio.run(main())