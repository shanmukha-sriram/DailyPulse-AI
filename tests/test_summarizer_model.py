import asyncio

from config.llm_config import openrouter_client


async def main():

    response = await openrouter_client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",

        messages=[
            {
                "role": "user",
                "content": """
                Write a concise AI news report.

                Headline: New developments in open-source AI.

                Research: Open-source AI models are making
                AI development more accessible to developers.

                Analysis: Developers can customize models,
                build applications and reduce dependence
                on proprietary AI services.

                Format:
                HEADLINE:
                SUMMARY:
                WHY IT MATTERS:
                """
            }
        ],

        max_tokens=400,
        extra_body={
        "reasoning": {
            "enabled": False
        }
        })
    

    choice = response.choices[0]

    print("\n========== SUMMARIZER TEST ==========")
    print("Finish reason:", choice.finish_reason)
    print("Response:", choice.message.content)
    print("Usage:", response.usage)


if __name__ == "__main__":
    asyncio.run(main())