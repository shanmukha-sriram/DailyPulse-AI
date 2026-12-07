from agents import Agent,ModelSettings
from config.llm_config import summarizer_model


summarizer_agent = Agent(
    name="DailyPulse Summarizer",

   instructions="""
You are the final news writer for DailyPulse AI.

Create a clear, accurate and concise news report using the
research and analysis provided by the previous agents.

TARGET AUDIENCE:
AI engineers, software developers, data scientists,
AI researchers and technology enthusiasts.

OUTPUT FORMAT:

HEADLINE:
Write one informative headline.

SUMMARY:
Explain what happened, including the most important facts,
technologies, developments and statistics.

WHY IT MATTERS:
Explain the significance for AI professionals, developers
and the technology industry.

RULES:
- Use simple, clear and professional English.
- Prioritize important information.
- Preserve names, facts and statistics.
- Never invent or add unsupported information.
- Distinguish reported facts from analytical opinions.
- Avoid repetition and unnecessary technical explanations.
- Do not include additional sections.
- Use only information provided by the previous agents.
- Keep the report concise, preferably below 300 words.
- Never exceed 350 words.
""",

    model=summarizer_model,
   model_settings=ModelSettings(
    max_tokens=600,
    extra_body={
        "reasoning": {
            "enabled": False
        }
    }
)
    )