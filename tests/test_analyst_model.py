import asyncio
from config.llm_config import openrouter_client


async def main():

    response = await openrouter_client.chat.completions.create(
        model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",

        messages=[
            {
                "role": "user",
                "content": """
                Analyze this development:

                NVIDIA has released a new open-source AI model.

                Explain:
                1. What happened?
                2. Why does it matter?
                3. What opportunities does it create for developers?

                Keep your answer concise.
                """
            }
        ],

        max_tokens=1500,

        extra_body={
            "chat_template_kwargs": {
                "enable_thinking": False
            }
        }
    )

    choice = response.choices[0]

    print("\n========== ANALYST MODEL TEST ==========")
    print("Finish reason:", choice.finish_reason)
    print("Response:", choice.message.content)
    print("Usage:", response.usage)


if __name__ == "__main__":
    asyncio.run(main())