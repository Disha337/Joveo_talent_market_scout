# Talent Market Scout

AI-powered hiring intelligence for Customer Success teams. The application searches Adzuna job advertisements, deduplicates and evaluates results, calculates transparent demand/compensation/skill indicators, and exports an evidence-backed report.

> Live market data requires Adzuna credentials. Gemini is optional for title/query planning. With no credentials, the graph reports zero observed postings and a setup limitation; it never substitutes synthetic postings for evidence.

## Features

- Real LangGraph `StateGraph`, TypedDict state, conditional routing, in-memory checkpointing, and resumable human clarification.
- Adzuna API integration, pagination, timeouts, rate-limit/error handling, normalization, and deduplication.
- Bounded search broadening (maximum two retries).
- Deterministic demand, annualized salary, and per-posting skill analysis.
- Pydantic-validated brief and JSON/Markdown exports.
- Streamlit dashboard and interactive CLI.
- Country-aware Adzuna market selection; common locations such as Austin, Texas infer the US market, while other locations use the configured country fallback.
- Test suite uses local data and does not make paid API calls.

## Screenshots

Add screenshots here after running the dashboard (request form, clarification pause, and completed report).

## Architecture

```mermaid
flowchart TD
  A[Request intake] --> B{Clear enough?}
  B -- No --> C[interrupt: clarify]
  C --> B
  B -- Yes --> D[Plan searches]
  D --> E[Adzuna fetch]
  E --> F[Normalize and deduplicate]
  F --> G[Evaluate relevance]
  G -->|Below minimum and retries remain| H[Broaden search]
  H --> E
  G -->|Enough or retry limit| I[Demand analysis]
  I --> J[Compensation analysis]
  J --> K[Skills analysis]
  K --> L[Validated market brief]
  L --> M[JSON and Markdown]
```

## Technology

Python 3.11+, LangGraph, LangChain, langchain-google-genai, Gemini, Adzuna Jobs API, Pydantic v2, Streamlit, Pandas, python-dotenv, and Pytest.

## Project structure

```text
talent-market-scout/
  app.py, main.py, config.py, requirements.txt
  agent/       graph, state, nodes, routing, prompts, schemas
  tools/       Adzuna client and LangChain tool
  analysis/    demand, compensation, skills, deduplication
  output/      Markdown formatting
  samples/     clear and ambiguous request templates
  docs/        technical write-up and demo script
  tests/       local unit and graph tests
```

## Prerequisites and installation

Install Python 3.11 or newer. In PowerShell:

```powershell
cd D:\JOVEO
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and add credentials. `GEMINI_MODEL` defaults to `gemini-2.0-flash`, but can be changed to a currently available model for your account. Create a Gemini key in [Google AI Studio](https://aistudio.google.com/app/apikey). Create Adzuna application credentials at [developer.adzuna.com](https://developer.adzuna.com/).

```dotenv
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-2.0-flash
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
ADZUNA_COUNTRY=in
MINIMUM_RESULTS=20
TARGET_RESULTS=100
MAX_RETRIES=2
BATCH_SIZE=50
```

Keep `.env` private. The default country code is India (`in`). The Streamlit form infers a market for common locations and lets you override it; the CLI uses `ADZUNA_COUNTRY` unless `country` is provided in the input JSON.

## Run

Start Streamlit:

```powershell
streamlit run app.py
```

Run a request in the CLI:

```powershell
python main.py --input samples/clear_request/input.json
```

For an interactive request, run `python main.py`; provide request JSON, then clarification JSON if the graph pauses. CLI thread ID defaults to `talent-market-scout-cli` and can be changed with `--thread-id`. The Streamlit session retains its thread ID. Both resume using `Command(resume=...)` and the same `MemorySaver` checkpoint. `MemorySaver` is in-process and resets when the process exits.

Generate sample reports by running the commands above after setting Adzuna credentials. Files under `samples/` are labeled templates, not fabricated results. The ambiguous sample asks about the role and Texas region and provides a sample response in `clarification.json`.

## Tests

```powershell
pytest -q
```

Unit tests do not require API keys or make network requests.

## Limitations

- Adzuna coverage and API quotas vary by country and query. Job ads represent observed employer activity, not the supply of candidates.
- Advertised salary fields may omit their pay period. Adzuna values are currently interpreted as annual, and this assumption is disclosed; nonmatching currencies are not converted.
- MemorySaver is suitable for a single-process demo, not durable production checkpoints.
- Gemini planning is optional and model availability depends on current account access. A deterministic role query is used if Gemini fails.
- Skill extraction uses a transparent local vocabulary and will miss unlisted terms.

## Future improvements

Durable checkpoint storage, richer locale-aware salary periods, auditable FX conversion, expanded skill taxonomy, production authentication, and source-link citations per finding.

## GitHub preparation

- Repository name: `talent-market-scout`
- Description: `Evidence-backed hiring market intelligence agent built with LangGraph, Adzuna, Gemini, and Streamlit.`
- Topics: `langgraph`, `langchain`, `generative-ai`, `hiring`, `market-research`, `adzuna`, `streamlit`, `python`

Initialize and commit:

```powershell
git init
git add .
git commit -m "Build Talent Market Scout agent"
```

Create a public repository named `talent-market-scout` in GitHub, then publish:

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/talent-market-scout.git
git push -u origin main
```

Do not add assessment source documents or `.env`. This workspace only prepares the repository; it has not been published.

## Technical interview walkthrough

Start by explaining that the graph separates orchestration from deterministic analysis. Demonstrate a vague `Engineer`/`Texas` request, show the checkpoint pause and resume, then discuss bounded broadening and URL/ID/content deduplication. Finish with salary period assumptions, Pydantic validation, evidence counts, and the distinction between employer demand and candidate supply.

