# Talent Market Scout — AI Hiring Market Intelligence Agent

An AI-powered hiring market intelligence agent built with Python, LangGraph, Gemini, and the Adzuna Jobs API.

Talent Market Scout analyzes real job advertisements to identify hiring demand signals, advertised compensation trends, and in-demand skills. It generates structured, evidence-backed market briefs in JSON and Markdown.

**Important:** Live market insights require valid Adzuna API credentials. Gemini is optional for search planning. When credentials are unavailable, the application reports zero observed postings rather than generating fabricated market evidence.

## Key Features

- **LangGraph StateGraph:** Typed workflow state, conditional routing, checkpointing, and resumable execution.
- **Human-in-the-Loop:** Uses LangGraph `interrupt()` to request clarification and `Command(resume=...)` to continue execution.
- **Live Job Search:** Retrieves job advertisements through the Adzuna Jobs API.
- **Search Optimization:** Normalizes postings, removes duplicates, evaluates relevance, and broadens searches when results are insufficient.
- **Bounded Retries:** Supports a maximum of two search retries.
- **Hiring Demand Analysis:** Calculates transparent indicators based on observed job advertisements.
- **Compensation Analysis:** Analyzes advertised salaries with documented period and currency assumptions.
- **Skills Analysis:** Identifies frequently requested skills from retrieved job descriptions.
- **Structured Output:** Validates market briefs using Pydantic and exports JSON and Markdown reports.
- **Streamlit Dashboard:** Provides an interactive interface for submitting requests and reviewing results.
- **CLI Support:** Allows the agent to run from the terminal.
- **Automated Tests:** Includes local tests that do not require paid API calls or live API credentials.

## Architecture

The application uses a shared LangGraph `StateGraph` for orchestration. Streamlit and the CLI both interact with the same graph implementation.

```mermaid
flowchart TD
    A[User Request] --> B{Request Clear?}
    B -->|No| C[Human Clarification]
    C --> B
    B -->|Yes| D[Search Planning]
    D --> E[Adzuna Job Search]
    E --> F[Normalize and Deduplicate]
    F --> G[Evaluate Relevance]
    G -->|Insufficient Results| H[Broaden Search]
    H --> E
    G -->|Sufficient or Retry Limit| I[Demand Analysis]
    I --> J[Compensation Analysis]
    J --> K[Skills Analysis]
    K --> L[Pydantic Validation]
    L --> M[JSON and Markdown Reports]
```

### Workflow

1. **Request Intake:** Accepts the user's job role, location, seniority, work preferences, and other available search criteria.
2. **Clarity Assessment:** Evaluates whether the request contains enough information to search effectively.
3. **Human Clarification:** Pauses execution using `interrupt()` when essential information is missing.
4. **Search Planning:** Creates search queries using Gemini when available, with deterministic fallback planning.
5. **Job Retrieval:** Calls the Adzuna Jobs API to retrieve real advertisements.
6. **Normalization and Deduplication:** Standardizes posting fields and removes duplicate advertisements.
7. **Relevance Evaluation:** Checks whether retrieved postings sufficiently match the request.
8. **Bounded Search Broadening:** Expands the search when results are insufficient, with a maximum of two retries.
9. **Market Analysis:** Calculates demand indicators, compensation statistics, and skill frequencies.
10. **Report Generation:** Validates the structured brief using Pydantic and exports JSON and Markdown.

## Human-in-the-Loop Design

The application uses LangGraph's native interruption and checkpointing capabilities.

- `interrupt()` pauses execution when clarification is required.
- `MemorySaver` stores the graph checkpoint.
- `Command(resume=answers)` resumes the interrupted workflow.
- A stable thread ID connects the original request and its resumed execution.

Both the CLI and Streamlit interface support clarification and resumption.

`MemorySaver` provides in-process checkpointing for demonstrations. Checkpoints are not durable across application restarts or multiple server workers.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| LangGraph | Agent workflow and orchestration |
| LangChain | Tool integration |
| Google Gemini | Optional search planning |
| Adzuna Jobs API | Live job advertisements |
| Pydantic v2 | Structured output validation |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| python-dotenv | Environment configuration |
| Pytest | Automated testing |

## Project Structure

```text
JOVEO/
│
├── agent/
│   ├── __init__.py
│   ├── graph.py
│   ├── nodes.py
│   ├── prompts.py
│   ├── routing.py
│   ├── schemas.py
│   └── state.py
│
├── analysis/
│   ├── __init__.py
│   ├── compensation.py
│   ├── deduplication.py
│   ├── demand.py
│   └── skills.py
│
├── tools/
│   ├── __init__.py
│   ├── adzuna.py
│   └── job_search.py
│
├── output/
│   ├── __init__.py
│   └── formatter.py
│
├── samples/
│   ├── clear_request/
│   │   ├── input.json
│   │   ├── output.json
│   │   ├── output.md
│   │   └── run_notes.md
│   │
│   └── ambiguous_request/
│       ├── input.json
│       ├── clarification.json
│       ├── output.json
│       ├── output.md
│       └── run_notes.md
│
├── docs/
│   ├── technical_writeup.md
│   └── demo_script.md
│
├── tests/
│   ├── test_adzuna.py
│   ├── test_clarification.py
│   ├── test_compensation.py
│   ├── test_country.py
│   ├── test_deduplication.py
│   ├── test_graph.py
│   ├── test_schemas.py
│   └── test_skills.py
│
├── app.py
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.12 recommended.
- Git.
- An Adzuna developer account for live job-search functionality.
- A Google Gemini API key if Gemini-based planning is desired.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Disha337/Joveo_talent_market_scout.git
cd Joveo_talent_market_scout
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure your credentials:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash

ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=in

MINIMUM_RESULTS=20
TARGET_RESULTS=100
MAX_RETRIES=2
BATCH_SIZE=50
```

Obtain API credentials from:

- Google Gemini: https://aistudio.google.com/app/apikey
- Adzuna: https://developer.adzuna.com/

The Adzuna country code defaults to India (`in`). API access depends on account activation, availability, and applicable rate limits.

**Security:** Never commit `.env` or share API credentials publicly. The repository includes `.env.example` as a configuration template.

## Running the Application

### Streamlit Dashboard

Start the interactive dashboard:

```powershell
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

```text
http://localhost:8501
```

Enter a hiring-market research request and follow the interface to clarify missing details and generate a report.

### Command-Line Interface

Run a predefined request:

```powershell
python main.py --input samples/clear_request/input.json
```

For an interactive request:

```powershell
python main.py
```

The CLI accepts the initial request and, when the graph pauses, the clarification response.

The CLI uses a stable thread ID by default (`talent-market-scout-cli`). A different ID can be supplied using `--thread-id`.

Both interfaces resume interrupted workflows using `Command(resume=...)` with the same checkpoint thread.

## Sample Runs

The `samples/` directory contains two example scenarios:

**1. Clear Request**

Demonstrates a sufficiently specified job-market research request and the expected structured output format.

**2. Ambiguous Request**

Demonstrates an incomplete request that requires human clarification before search execution. It includes the initial input, clarification response, and output files.

Sample files must be interpreted according to their accompanying run notes. Templates or illustrative outputs are not presented as live Adzuna evidence. To generate evidence-backed reports, configure valid API credentials and execute the application.

## Running Tests

Run the automated test suite:

```powershell
python -m pytest -q
```

The tests use local test data and do not require live Adzuna requests or paid API calls.

The current development test result is **15 passed** using Python 3.12.

## Analysis Methodology and Assumptions

### Hiring Demand

Job-advertisement volume is used as an observable proxy for employer hiring activity. It does not directly measure candidate supply or total market demand.

### Compensation

Salary analysis uses disclosed salary information from retrieved advertisements.

Where salary periods are available, supported conversions use these annualization assumptions:

- 2,080 working hours per year.
- 260 working days per year.

When the API does not expose a salary period, values are treated as annual and this limitation is recorded. Foreign-exchange rates are not guessed, and incompatible currencies are excluded rather than silently converted.

### Skills

Skill frequency is calculated using a local, transparent vocabulary against unique job postings. Skills absent from that vocabulary may not be detected.

### Evidence Confidence

The application uses supporting-posting counts as a conservative confidence guide:

- HIGH: 30 or more supporting postings.
- MEDIUM: 10–29 supporting postings.
- LOW: Fewer than 10 postings or insufficient evidence.

These thresholds are practical evidence indicators, not statistical guarantees.

## Limitations and Failure Handling

- Adzuna coverage, API availability, and request quotas vary by market.
- Missing credentials result in zero observed postings rather than fabricated evidence.
- API errors, timeouts, rate limits, and malformed responses are handled and recorded.
- Duplicate advertisements are removed before analysis.
- Search broadening is bounded to a maximum of two retries.
- Salary reporting depends on the information disclosed in advertisements.
- Gemini is optional; deterministic planning is available as a fallback.
- `MemorySaver` is in-process and is not a production-grade persistent checkpoint store.
- The local skill vocabulary may miss relevant terms.

## Future Improvements

- Durable database-backed LangGraph checkpoints.
- More comprehensive country-specific salary-period handling.
- Auditable foreign-exchange conversion with source provenance.
- Expanded skill taxonomies and better skill normalization.
- Configurable relevance review and stronger evidence-confidence assessment.
- Source-level links for individual market insights.
- Production authentication, monitoring, and deployment.

## Technical Walkthrough

The recommended demonstration starts with a clear job-market request, explains the LangGraph nodes and conditional edges, then demonstrates an ambiguous request and the human clarification pause.

The workflow can be resumed using the same thread ID and checkpoint. The final demonstration should explain Adzuna retrieval, bounded retries, deduplication, deterministic analysis, Pydantic validation, and JSON/Markdown report generation.

---

**Developed for the Joveo AI Enablement Fellowship Technical Assessment.**