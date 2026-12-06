import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled
)

load_dotenv()

# Disable OpenAI tracing because we are using external providers
set_tracing_disabled(True)


# ==========================================
# API KEYS
# ==========================================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing!")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is missing!")


# ==========================================
# GROQ CLIENT
# ==========================================

groq_client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    max_retries=0
)


# ==========================================
# OPENROUTER CLIENT
# ==========================================

openrouter_client = AsyncOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    max_retries=0
)

# ==========================================
# MODEL CONFIGURATIONS
# ==========================================

# 1. RESEARCHER MODEL - GROQ

researcher_model = OpenAIChatCompletionsModel(
    model="openai/gpt-oss-120b",
    openai_client=groq_client
)


# 2. ANALYST MODEL - OPENROUTER

analyst_model = OpenAIChatCompletionsModel(
    model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    openai_client=openrouter_client
)


# 3. SUMMARIZER MODEL - OPENROUTER

summarizer_model = OpenAIChatCompletionsModel(
    model="nvidia/nemotron-3.5-lightning:free",
    openai_client=openrouter_client
)




model = researcher_model


print("DailyPulse AI model configurations loaded!")

print("Researcher: Groq - GPT-OSS 120B")
print("Analyst: OpenRouter - Nemotron nano-omni-30B-A3B-Reasoning")
print("Summarizer: OpenRouter - Nemotron 3.5 Lightning")
