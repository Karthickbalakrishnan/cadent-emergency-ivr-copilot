# Cadent Emergency IVR Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-111827)](https://www.crewai.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A human-in-the-loop emergency IVR decision-support prototype that helps gas-network advisers review caller transcripts, verify incident details, and stream the output of a three-agent CrewAI workflow through a Streamlit interface.

> [!CAUTION]
> This project is a demonstration only. It is not an approved emergency-dispatch system and must not replace official Cadent procedures, authorised advisers, or the National Gas Emergency Service. If someone smells gas, follow official safety instructions and call **0800 111 999**.

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Using the Application](#using-the-application)
- [Audit and CRM Behaviour](#audit-and-crm-behaviour)
- [Project Structure](#project-structure)
- [Safety and Operational Limitations](#safety-and-operational-limitations)
- [Development Status](#development-status)
- [Contributing](#contributing)
- [License](#license)
- [Disclaimer](#disclaimer)

## Overview

Cadent Emergency IVR Co-Pilot provides an adviser-facing workspace for reviewing ASR or IVR caller transcripts. An adviser can correct locations and postcodes, confirm the details, and start a sequential CrewAI run.

The workflow consists of:

1. **Assistant** — retrieves embedded SOP guidance and prepares safety and intake information.
2. **Web Search Assistant** — attempts to verify guidance using Serper, with a resilient offline fallback.
3. **Entry Agent** — creates a Pydantic audit record and writes the complete run to `answers.txt`.

The Streamlit interface also extracts a small set of practical signals, including priority, location, likely source, and vulnerable-caller indicators.

## Key Features

- Human verification of ASR-derived transcripts before agent execution
- Editable caller transcript with original-ASR comparison
- Sequential three-agent CrewAI orchestration
- Live callback-based updates for agent output
- Embedded, keyword-based SOP retrieval for offline-first resilience
- Serper-backed web verification with automatic fallback guidance
- Pydantic `DispatchAuditRecord` output
- Thread-safe append operations for local `answers.txt` records
- Priority, postcode, hazard-source, and PSR/risk signal extraction
- Built-in Birmingham and Coventry demonstration call feeds
- Enterprise-styled, responsive Streamlit interface
- Simulated CRM attachment workflow

## How It Works

```text
┌─────────────────────────────┐
│ Caller transcript / ASR     │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ Streamlit transcript review │
│ Adviser correction + approval│
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ 1. Assistant Agent          │
│ SOP retrieval and intake    │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ 2. Web Search Assistant     │
│ Serper verification or fallback│
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ 3. Entry Agent              │
│ Pydantic audit + answers.txt│
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│ Streamlit results and download│
└─────────────────────────────┘
```

The UI currently calculates basic call signals with regular expressions and keyword matching. These signals are screening aids; they are not a substitute for trained human triage.

## Architecture

| Module | Responsibility |
|---|---|
| `app.py` | Streamlit UI, transcript editing, basic signal extraction, execution callbacks, and CRM placeholder |
| `agents.py` | Pydantic audit model and sequential CrewAI agent/task orchestration |
| `tools.py` | Embedded SOP corpus, SOP scoring, resilient web search, and audit persistence |
| `requirements.txt` | Python dependencies |
| `.env` | Optional local environment-variable configuration; keep real secrets out of source control |
| `answers.txt` | Generated audit log; created and appended to at runtime |

## Technology Stack

| Component | Purpose |
|---|---|
| Python 3.10+ | Runtime |
| Streamlit | Adviser-facing interface |
| CrewAI | Sequential multi-agent workflow |
| CrewAI Tools | Serper web-search integration |
| Pydantic 2 | Structured dispatch audit model |
| OpenAI API | `gpt-4o-mini` agent model |
| Serper API | Live web-search verification |
| python-dotenv | Local environment-variable loading |

## Getting Started

### Prerequisites

- Python 3.10 or newer
- An OpenAI API key
- A Serper API key for live web search
- Internet access for OpenAI and Serper

### 1. Clone the repository

```bash
git clone https://github.com/Karthickbalakrishnan/cadent-emergency-ivr-copilot.git
cd cadent-emergency-ivr-copilot
```

### 2. Create a virtual environment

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

### 4. Run the application

```bash
streamlit run app.py
```

Open the local URL shown in the terminal, typically `http://localhost:8501`.

## Configuration

Create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your-openai-api-key
SERPER_API_KEY=your-serper-api-key
```

Or export the variables in your shell:

**macOS / Linux**

```bash
export OPENAI_API_KEY="your-openai-api-key"
export SERPER_API_KEY="your-serper-api-key"
```

**Windows PowerShell**

```powershell
$env:OPENAI_API_KEY="your-openai-api-key"
$env:SERPER_API_KEY="your-serper-api-key"
```

| Variable | Required | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | Yes | Authenticates calls made by the CrewAI agents |
| `SERPER_API_KEY` | Yes for live search | Enables live web-search verification |

> [!WARNING]
> Never commit real credentials. Use environment variables or a secret manager in deployed environments.

The application also requires both keys before it permits the crew to start. The Serper tool contains its own offline fallback, but the UI does not currently bypass the missing-key check.

## Using the Application

1. Review or correct the caller transcript in the left panel.
2. Check the extracted priority, location, source, and PSR/risk details.
3. Confirm the postcode and details using the verification checkbox.
4. Select **Approve & Run Crew**.
5. Follow the live status updates while the three agents run.
6. Review each agent answer in the result panel or the **answers.txt** tab.
7. Download the generated audit log from the sidebar.

The sidebar provides two demonstration transcripts:

- Kitchen gas smell in Birmingham
- Street-meter smell in Coventry

## Audit and CRM Behaviour

### Local audit log

A successful run appends a timestamped record to `answers.txt`. The record contains:

- Execution timestamp
- Priority level
- Postcode or area
- Human verification status
- Advisor-verified transcript
- Assistant answer
- Web Search Assistant answer

Each run currently appends to the file. A local file lock protects writes from concurrent threads, but this is not a database-backed or immutable audit store.

### CRM placeholder

The CRM tab accepts a ticket ID and displays a simulated success state. It does not currently make an external API call or attach a real file.

A `sync_to_cadent_crm()` function exists in `tools.py` and writes `crm_dispatch_queue.json`, but it is not wired to the Streamlit UI.

## Project Structure

```text
cadent-emergency-ivr-copilot/
├── app.py             # Streamlit interface and UI callbacks
├── agents.py          # CrewAI agents, tasks, crew, and audit model
├── tools.py           # SOP, web search, and file-audit tools
├── requirements.txt   # Runtime dependencies
├── LICENSE            # MIT License
└── README.md          # Project documentation
```

## Safety and Operational Limitations

- Model output may be incomplete, outdated, or incorrect and requires human verification.
- Live search results should not be treated as an approved operating procedure.
- Embedded SOP text is demonstration content and is not formally governed or version-controlled.
- The postcode, source, and priority detectors use basic heuristics rather than validated triage rules.
- The application has no authentication, authorization, or role management.
- The CRM integration is simulated.
- `answers.txt` is a local text artifact, not an immutable audit system.
- Streamlit state is in-memory and session-specific.
- The repository does not contain a test suite or CI workflow.
- The implementation is not suitable for operational emergency dispatch without validation and governance.

## Development Status

The repository is a functional local prototype, but several areas need work before production use:

- Align the `app.py` crew call with the full `run_support_crew_streaming()` signature
- Add unit and integration tests
- Pin dependencies in a lock file
- Add CI for linting, tests, and startup checks
- Use a secret manager for credentials
- Implement authentication and role-based access
- Replace regex triage with reviewed, deterministic safety rules
- Add approved SOP versioning and policy governance
- Integrate an external CRM or incident-management API
- Add durable, append-only, access-controlled audit storage
- Define data retention, privacy, and incident-response procedures
- Add provider retries and observable error telemetry

The repository also retains a possible runtime call mismatch: `agents.py` currently expects postcode, priority, HITL, and callback parameters, while `app.py` passes fewer arguments. This must be reconciled before the crew can execute consistently.

## Contributing

Contributions are welcome for documentation, tests, UI improvements, reliability, and production-readiness work.

1. Fork the repository.
2. Create a feature branch.
3. Add tests for new behavior.
4. Run syntax and startup checks.
5. Open a pull request that describes operational and security implications.

## License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Karthick Balakrishnan

## Disclaimer

Cadent Emergency IVR Co-Pilot is an independent prototype unless formally approved and deployed by Cadent or an authorised operator. Cadent, trademarks, and emergency guidance remain the property of their respective owners. No affiliation or endorsement is implied.
