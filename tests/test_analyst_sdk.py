import asyncio

from agents import Agent, Runner, ModelSettings
from config.llm_config import analyst_model


async def main():

    test_agent = Agent(
        name="Analyst SDK Test",

        instructions="""
        Analyze the following development.

        Explain:
        1. What happened?
        2. Why does it matter?
        3. What opportunities does it create for developers?

        Keep your response concise.
        """,

        model=analyst_model,

        model_settings=ModelSettings(
            max_tokens=1500,
            extra_body={
                "chat_template_kwargs": {
                    "enable_thinking": False
                }
            }
        )
    )

    result = await Runner.run(
        test_agent,
        "NVIDIA announced a new open-source AI model."
    )

    print("\n========== AGENTS SDK TEST ==========")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())