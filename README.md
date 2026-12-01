# Cadent Emergency IVR Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-111827)](https://www.crewai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A human-in-the-loop emergency IVR decision-support application for Cadent Gas advisers. It combines a Streamlit interface, a sequential three-agent CrewAI workflow, local emergency SOP retrieval, Serper web search, Pydantic audit structures, and a local audit-log artifact.

> [!IMPORTANT]
> This repository is a demonstration and operational decision-support prototype. It does not replace emergency procedures, authorised advisers, or official Cadent systems. If anyone smells gas, follow official local procedures and contact the National Gas Emergency Service on **0800 111 999**.

## Overview

The application presents a caller transcript in an adviser-facing interface. The adviser may correct ASR errors, validate the postcode and location, and approve execution. The crew then:

1. Retrieves matching local SOP guidance.
2. Searches for live Cadent-related guidance through Serper.
3. Attempts to persist a structured audit record to `answers.txt`.

The UI also extracts basic call signals and provides a simulated CRM hand-off tab. CRM synchronisation is currently UI-only; it does not call an external CRM API.

## Key Features

- Human verification of ASR transcripts and advisory corrections
- Sequential CrewAI execution with callbacks for live UI updates
- Local, offline-first Cadent SOP retrieval using keyword scoring
- Serper-based network guidance verification with offline fallback
- Priority, postcode/location, source, and PSR/risk signal extraction
- Pydantic `DispatchAuditRecord` model for structured audit metadata
- Plain-text audit generation in `answers.txt`
- Accessible, responsive Streamlit layout
- Demonstration call feeds for Birmingham and Coventry scenarios

## Architecture

```text
Caller transcript / ASR output
            |
            v
Streamlit verification and signal extraction
            |
            v
[1] Assistant Agent
    - Calls HybridPolicyRetrieverTool
    - Produces confirmed details and immediate safety steps
            |
            v
[2] Web Search Assistant
    - Calls ResilientWebSearchTool
    - Uses Serper when available, otherwise returns offline fallback guidance
            |
            v
[3] Entry Agent
    - Builds DispatchAuditRecord
    - Writes the complete run to answers.txt
            |
            v
Streamlit result tabs and local log download
```

### Runtime modules

| Module | Responsibility |
|---|---|
| `app.py` | Streamlit UI, transcript editing, basic signal extraction, callbacks, and CRM placeholder |
| `agents.py` | Pydantic audit model and three-agent sequential CrewAI orchestration |
| `tools.py` | Embedded SOP corpus, keyword retrieval, resilient web search, and audit writing |
| `requirements.txt` | Python dependency declarations |
| `answers.txt` | Latest generated local dispatch and audit record |

## Technology Stack

| Component | Purpose |
|---|---|
| Python 3.10+ | Application runtime |
| Streamlit | Adviser-facing interface and live result panels |
| CrewAI | Sequential multi-agent orchestration |
| CrewAI Tools | Serper web-search integration |
| Pydantic 2 | Structured dispatch audit response |
| OpenAI API | `gpt-4o-mini` model used by agents |
| Serper API | Optional live web verification |
| python-dotenv | Loading environment variables from `.env` |

## Prerequisites

- Python 3.10 or newer
- An OpenAI API key
- A Serper API key for live web-search results
- Internet access for OpenAI and Serper calls

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/Karthickbalakrishnan/cadent-emergency-ivr-copilot.git
cd cadent-emergency-ivr-copilot
```

### 2. Create and activate a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure API keys

Create or update `.env`:

```dotenv
OPENAI_API_KEY=your-openai-api-key
SERPER_API_KEY=your-serper-api-key
```

Alternatively, export them in your shell:

```bash
export OPENAI_API_KEY="your-openai-api-key"
export SERPER_API_KEY="your-serper-api-key"
```

For Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="your-openai-api-key"
$env:SERPER_API_KEY="your-serper-api-key"
```

> [!WARNING]
> Never commit real API credentials. Add a real `.env` to `.gitignore` and keep credentials in a secret manager for deployed environments.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed by Streamlit, usually `http://localhost:8501`.

## Using the Application

1. Review or correct the caller transcript in the left panel.
2. Check the extracted priority, location, source, and PSR/risk signals.
3. Confirm the postcode and details using the verification checkbox.
4. Select **Approve & Run Crew**.
5. Review the progressive Assistant and Web Search Assistant outputs.
6. Open the **answers.txt** tab to inspect the latest audit record.
7. Download the record from the sidebar.

The sidebar includes two demonstration call feeds:

- Kitchen gas smell in Birmingham
- Street meter smell in Coventry

## Environment Variables

| Variable | Required | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | Yes | Runs the CrewAI agents with `gpt-4o-mini` |
| `SERPER_API_KEY` | Yes for live search | Enables the Serper web-search tool |

The Streamlit sidebar indicates whether both keys are detected. The current UI blocks crew execution if either key is missing, even though the web-search tool contains an offline fallback.

## Audit and Persistence Behaviour

A successful run writes `answers.txt` using `save_full_dispatch_record()`. The record includes:

- Execution timestamp
- Priority level
- Postcode or area
- Human verification status
- Verified caller transcript
- Assistant answer
- Web Search Assistant answer

The file is overwritten on each run. It is a demonstration artifact, not an append-only audit store or transactional database.

## Custom CrewAI Tools

| Tool | Behaviour |
|---|---|
| `HybridPolicyRetrieverTool` | Scores embedded SOP documents by keyword overlap and returns all three SOP entries |
| `ResilientWebSearchTool` | Calls Serper; returns a fallback when Serper is missing or a request fails |
| `WriteEmergencyDispatchLog` | Writes the latest run buffer to `answers.txt` |

## Safety and Operational Notes

- Treat model and web-search output as draft decision support that requires adviser verification.
- Do not direct callers to remain in or enter a potentially hazardous property.
- Do not use the SOP text or CRM placeholder as an approved operational system without formal validation.
- Review privacy, accessibility, data retention, information security, and legal requirements before production use.
- The application is not a replacement for real-time incident management or emergency dispatch systems.

## Known Implementation Gaps

The repository is a prototype and includes these known gaps:

- `app.py` calls `run_support_crew_streaming()` with a signature that does not match `agents.py`; the call must pass postcode, priority, and HITL values consistently.
- The CRM tab stores only UI state and does not create or attach files in an external CRM.
- `sync_to_cadent_crm()` exists in `tools.py` but is not wired into the Streamlit UI.
- `answers.txt` is overwritten rather than append-only or database-backed.
- SOP scoring is a simple embedded keyword ranking, not a managed policy-retrieval system.
- Streamlit state is in-memory and has no authentication or role management.
- The repository has no automated tests or CI workflow.
- Responses may be nondeterministic and may contain incomplete or stale search information.
- Local fallback guidance should be reviewed and approved before any operational use.

## Development Checks

There is currently no test suite or configuration for linting. Basic Python syntax validation can be run with:

```bash
python -m compileall app.py agents.py tools.py
streamlit run app.py
```

Before production deployment, add:

- Unit tests for signal extraction and SOP scoring
- Integration tests for CrewAI callbacks and audit writing
- A pinned dependency lock file
- CI for linting, tests, and Streamlit startup
- Secret-manager integration
- Authenticated, role-based access
- Real CRM or incident-management adapters
- Append-only audit storage with retention policies
- Versioned, approved SOP management
- Provider fallback and resilient error handling
- Deterministic safety-rule validation outside the language model

## Contributing

1. Fork the repository.
2. Create a focused feature branch.
3. Add or update tests for behavioural changes.
4. Run the development checks above.
5. Open a pull request describing operational, security, and UI impact.

## License

This project is licensed under the [MIT License](LICENSE).

## Disclaimer

Cadent Emergency IVR Co-Pilot is an independent demonstration project unless explicitly approved and deployed by Cadent or an authorised operator. Cadent trademarks and emergency guidance remain the property of their respective owners.
