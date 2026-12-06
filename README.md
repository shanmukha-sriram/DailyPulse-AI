# 📰 DailyPulse AI

**An AI-powered automated news intelligence system that researches, analyzes, and summarizes the latest AI and technology news.**

DailyPulse AI collects news from multiple technology sources, identifies important developments, removes duplicate articles, and delivers concise, AI-generated news digests directly to Telegram.

Built using a multi-agent architecture with three specialized AI agents: **Researcher → Analyst → Summarizer**.

---

## 🚀 Key Features

- **Automated News Collection:** Fetches articles published within the last 24 hours from eight RSS sources.
- **Article Extraction:** Extracts article content for deeper analysis.
- **AI-Powered Classification:** Categorizes news into relevant AI and technology domains.
- **Importance Scoring:** Prioritizes articles based on category relevance and impact-related keywords.
- **Semantic Duplicate Detection:** Uses Sentence Transformers and cosine similarity to identify duplicate coverage.
- **Multi-Agent Architecture:** Three specialized agents collaborate to research, analyze, and summarize news.
- **Intelligent Article Selection:** Processes up to six highest-priority, unique, unprocessed articles.
- **Telegram Integration:** Delivers formatted news digests with clickable original article links.
- **SQLite Database:** Stores articles, reports, and duplicate relationships.
- **Automated Scheduling:** Supports daily execution through APScheduler and GitHub Actions.
- **API Reliability:** Includes retry handling and request pacing.

---

## 🏗️ System Architecture

```text
                RSS NEWS SOURCES
                       |
                       v
              News Collection
                       |
                       v
              Article Extraction
                       |
                       v
                SQLite Database
                       |
                       v
              Article Classification
                       |
                       v
               Importance Scoring
                       |
                       v
             Duplicate Detection
                       |
                       v
             Top 6 Article Selection
                       |
                       v
              RESEARCHER AGENT
                    (Groq)
                       |
                       v
               ANALYST AGENT
                 (OpenRouter)
                       |
                       v
             SUMMARIZER AGENT
                 (OpenRouter)
                       |
                       v
                SQLite Reports
                       |
                       v
              TELEGRAM NEWS DIGEST
```

---

## 🤖 AI Agents

DailyPulse AI uses three specialized agents.

| Agent | Responsibility | Provider | Model |
|---|---|---|---|
| Researcher | Extracts important facts, developments, technologies, and relevant details | Groq | GPT-OSS 120B |
| Analyst | Explains significance, opportunities, and potential challenges | OpenRouter | Nemotron 3 Nano Omni |
| Summarizer | Generates the final concise news report | OpenRouter | Nemotron 3.5 Lightning |

### Final News Output

Each article is presented using three sections:

1. **Headline**
2. **Summary**
3. **Why It Matters**

The target is approximately 300 words per article, with a maximum of 350 words.

---

## 📰 News Sources

DailyPulse AI currently collects news from eight configured RSS feeds:

1. TechCrunch
2. The Verge
3. MIT Technology Review
4. OpenAI
5. Google AI
6. Hugging Face
7. NVIDIA
8. GitHub

Articles are filtered using a rolling 24-hour publication window.

---

## 🧠 Duplicate Detection

The project uses the Sentence Transformers model:

`all-MiniLM-L6-v2`

- Generates semantic embeddings for articles.
- Calculates cosine similarity between article embeddings.
- Uses a similarity threshold of **0.85** by default.
- Retains the higher-priority article.
- Stores duplicate relationships in SQLite using `duplicate_of`.
- Excludes identified duplicates from article selection.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.13 |
| Agent Framework | OpenAI Agents SDK |
| LLM Providers | Groq, OpenRouter |
| Embeddings | Sentence Transformers |
| Deep Learning | PyTorch |
| Database | SQLite |
| News Collection | Feedparser, RSS |
| Article Extraction | Trafilatura |
| Messaging | Telegram Bot API |
| Scheduling | APScheduler |
| Containerization | Docker |
| Automation | GitHub Actions |
| API Reliability | Retry Handling, Request Pacing |

---

## 📂 Project Structure

```text
DailyPulse-AI/
│
├── .github/
│   └── workflows/
│       └── daily-pulse.yml
│
├── config/
│   ├── llm_config.py
│   └── news_sources.py
│
├── daily_agents/
│   ├── researcher_agent.py
│   ├── analyst_agent.py
│   └── summarizer_agent.py
│
├── database/
│
├── logs/
│
├── tools/
│   ├── api_retry.py
│   ├── article_extractor.py
│   ├── classifier.py
│   ├── database.py
│   ├── duplicate_detector.py
│   ├── importance_scorer.py
│   ├── news_fetcher.py
│   ├── news_selector.py
│   ├── request_pacing.py
│   └── telegram_bot.py
│
├── workflows/
│   └── daily_news_workflow.py
│
├── Dockerfile
├── main.py
└── requirements.txt
```

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shanmukha-sriram/DailyPulse-AI.git

cd DailyPulse-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install CPU-only PyTorch:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Install project dependencies:

```bash
pip install -r requirements.txt
pip install sentence-transformers
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

You need API credentials from Groq and OpenRouter and Telegram bot credentials.

**Important:** Never upload your `.env` file or expose API keys and bot tokens publicly.

### 5. Run the application

Start the daily scheduler:

```bash
python main.py
```

The local scheduler is configured to execute the pipeline daily at **8:00 AM IST**.

To trigger a manual execution:

```bash
python -c "from main import run_daily_pipeline; run_daily_pipeline()"
```

**Note:** Manual execution triggers real API requests and may send a Telegram digest.

---

## 🐳 Docker Deployment

Build the Docker image:

```bash
docker build -t dailypulse-ai .
```

Run the container:

```bash
docker run --env-file .env dailypulse-ai
```

The container starts the DailyPulse AI scheduler.

For persistent operation, configure durable storage for the SQLite database and logs.

---

## ⚡ GitHub Actions Automation

DailyPulse AI supports automated execution through GitHub Actions.

**Scheduled execution:**
- Cron: `35 2 * * *` UTC
- Equivalent time: **8:05 AM IST**

Manual execution is also available through the GitHub Actions `workflow_dispatch` option.

Configure these repository secrets under:

**GitHub → Settings → Secrets and variables → Actions**

- `GROQ_API_KEY`
- `OPENROUTER_API_KEY`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

GitHub Actions cache is currently used for SQLite database restoration. It is not guaranteed permanent storage.

---

## 📌 Current Project Scope

- Collects news from eight configured RSS feeds.
- Processes articles published within the previous 24 hours.
- Selects up to six highest-priority eligible articles per run.
- Uses three AI agents for research, analysis, and summarization.
- Filters semantically similar articles.
- Delivers the final digest through Telegram.

### Current Limitations

- News coverage depends on the configured RSS sources.
- Semantic duplicate detection depends on the similarity threshold.
- External APIs may experience rate limits or availability issues.
- GitHub Actions cache does not provide guaranteed permanent database storage.

---

## 🎯 Project Objective

The objective of DailyPulse AI is to demonstrate how multi-agent AI systems can automate a real-world information workflow.

The project combines:

- Multi-agent orchestration
- LLM integration
- Semantic similarity and embeddings
- Automated data collection
- Database management
- API reliability
- Docker deployment
- CI/CD automation

---

## 👨‍💻 Author

**Shanmukha Sriram**

Aspiring AI Engineer | AI & Data Science

GitHub: https://github.com/shanmukha-sriram

LinkedIn: https://www.linkedin.com/in/shanmukha-sriram-poluparthi/

---

⭐ If you find this project interesting, consider giving the repository a star!