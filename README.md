# Cadent Emergency IVR Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-111827)](https://www.crewai.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An adviser-facing emergency IVR decision-support prototype built with **CrewAI, Pydantic, Streamlit, OpenAI, and Serper**. It lets a human operator verify caller transcripts, run a sequential three-agent investigation, review the generated guidance, and retain a local audit record.

> [!CAUTION]
> **Demonstration project — not an emergency-dispatch system.** This application does not replace Cadent procedures, trained advisers, validated triage rules, or the National Gas Emergency Service. In a real gas emergency, call **0800 111 999** in the United Kingdom.

## Table of Contents

- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Usage](#usage)
- [Audit and CRM Behaviour](#audit-and-crm-behaviour)
- [Testing](#testing)
- [Security and Operational Considerations](#security-and-operational-considerations)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [License](#license)

## Key Features

- Human-in-the-loop verification of ASR or IVR caller transcripts
- Editable postcode and incident details with visible ASR-versus-adviser differences
- Heuristic extraction of location, priority, gas-source, and vulnerable-caller signals
- Sequential CrewAI workflow with live progress callbacks
- Offline-first SOP retrieval using an embedded Cadent-style policy corpus
- Resilient web verification through Serper with emergency-service fallback guidance
- Pydantic-based structured dispatch audit output
- Thread-safe append operations for local `answers.txt` audit logs
- Downloadable audit records and a placeholder CRM dispatch workflow
- Two demonstration call scenarios: Birmingham kitchen gas smell and Coventry street-meter smell
- Accessible, enterprise-styled Streamlit interface

## How It Works

```text
Caller / ASR transcript
        │
        ▼
Streamlit adviser workspace
 • Verify postcode and location
 • Review extracted call signals
 • Approve execution
        │
        ▼
1. Assistant Agent
 • Retrieve SOP guidance
 • Prepare safety steps and missing intake fields
        │
        ▼
2. Web Search Assistant
 • Search Cadent Gas guidance through Serper
 • Return offline fallback when search or credentials are unavailable
        │
        ▼
3. Entry Agent
 • Write both agent outputs and the verified transcript to answers.txt
 • Produce a Pydantic dispatch audit record
        │
        ▼
Streamlit results, audit download, and CRM placeholder
```

The UI identifies basic signals using regular expressions and keyword matching. These values are informational only and must be reviewed by a trained human operator.

## Technology Stack

| Component | Purpose |
|---|---|
| Python 3.10+ | Application runtime |
| Streamlit | Adviser-facing web interface |
| CrewAI | Sequential multi-agent orchestration |
| CrewAI Tools | Serper search integration |
| Pydantic 2 | Structured dispatch audit model |
| OpenAI API | Agent language-model provider |
| Serper API | Optional live web-search verification |
| python-dotenv | Loading local environment variables |

## Project Structure

```text
cadent-emergency-ivr-copilot/
├── app.py             # Streamlit interface, UI state, callbacks, and CRM placeholder
├── agents.py          # CrewAI agents, tasks, crew, and Pydantic audit model
├── tools.py           # SOP corpus, search tools, audit logging, and CRM adapter
├── test_tools.py      # Standalone unit tests for core tool behaviour
├── requirements.txt   # Python dependencies
├── .env               # Local environment variables; do not commit real secrets
├── LICENSE            # MIT License
└── README.md          # Project documentation
```

Runtime-generated files:

- `answers.txt` — append-only audit record for completed or safely recovered runs
- `crm_dispatch_queue.json` — latest locally queued CRM payload

## Getting Started

### Prerequisites

- Python 3.10 or newer
- An OpenAI API key
- An optional Serper API key for live web search
- Internet access for OpenAI and, when configured, Serper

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

### 4. Configure credentials

Create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your-openai-api-key
SERPER_API_KEY=your-serper-api-key
```

`SERPER_API_KEY` is optional. The UI reports live search availability and the web-search tool provides a fallback when the key is missing or search fails.

Alternatively, export the variables in the active shell:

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

### 5. Start the application

```bash
streamlit run app.py
```

Open the local URL reported by Streamlit, normally `http://localhost:8501`.

## Configuration

| Variable | Required | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | Yes | Required to execute the CrewAI agents |
| `SERPER_API_KEY` | No | Enables live web-search verification; otherwise an offline fallback is used |

> [!WARNING]
> Never commit real API credentials. Use environment variables or a managed secret provider for deployed environments.

## Usage

1. Review or replace the default caller transcript in the left panel.
2. Correct any ASR misheard postcode or location.
3. Review the extracted priority, location, gas-source, and PSR/risk information.
4. Check the human-verification confirmation.
5. Select **Approve & Run Crew**.
6. Observe live updates from the Assistant and Web Search Assistant.
7. Review the generated output or open the **answers.txt** tab.
8. Download the audit log from the sidebar or submit the CRM placeholder payload.

The sidebar includes:

- **Call 1:** Indoor kitchen leak in Birmingham
- **Call 2:** Street-meter smell in Coventry

## Audit and CRM Behaviour

### Local audit log

Each successful or safely recovered crew run appends a timestamped record to `answers.txt`, including:

- Execution timestamp
- Priority level
- Postcode or area
- Human-verification status
- Verified caller transcript
- Assistant answer
- Web Search Assistant answer

File writes are protected by a process-level `threading.Lock`. This is suitable for local demonstration use, but it is not a durable, immutable, access-controlled audit solution.

### CRM integration

The current CRM experience is a simulation:

- The Streamlit CRM tab accepts a ticket ID and writes a payload locally through `sync_to_cadent_crm()`.
- `crm_dispatch_queue.json` stores the latest simulated queue record.
- No external CRM API call is made.

The local implementation should not be treated as a production dispatch integration.

## Testing

Run the included standalone tests:

```bash
python test_tools.py
```

The tests cover:

- SOP retrieval for an indoor gas smell
- Offline fallback when the Serper key is absent
- Full audit-record persistence

For pytest-based execution:

```bash
pytest test_tools.py
```

## Security and Operational Considerations

- Keep API credentials outside source control.
- The application has no authentication or role-based access control.
- Streamlit session state is in memory and session-specific.
- Audit logs contain caller information and may require retention, encryption, masking, or deletion controls.
- Live search output is not an approved operating procedure.
- The embedded SOP text is demonstration content and is not formally versioned or governed.
- The CRM adapter is a local prototype, not a Cadent system integration.
- Provider calls can incur API costs and may return incomplete or incorrect output.
- No analytics, telemetry, retry policy, or incident-monitoring system is included.

## Known Limitations

- Priority and location extraction use simple regular expressions and keyword lists.
- The repository is missing a production test suite and CI workflow.
- Dependencies use minimum-version constraints rather than a lock file.
- The UI may require both OpenAI and Serper credentials even though Serper has an offline fallback.
- `answers.txt` and `crm_dispatch_queue.json` are local text and JSON files.
- The Pydantic audit model is not currently used as a database or external event schema.
- The prototype has not been operationally assessed, safety-assessed, or formally approved.

Before production use, add validated triage rules, approved SOP governance, authentication, secure audit storage, CRM integration, observability, data-retention controls, testing, and appropriate safety sign-off.

## Contributing

1. Fork the repository.
2. Create a descriptive feature branch.
3. Follow the existing Python and Streamlit conventions.
4. Add tests for retrieval, agent callbacks, persistence, or UI behaviour.
5. Run syntax and startup checks before submitting a pull request.
6. Document safety, privacy, and operational implications for any production-readiness change.

## License

Licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Karthick Balakrishnan.
