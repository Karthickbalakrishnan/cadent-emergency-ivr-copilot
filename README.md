# Cadent Emergency IVR Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-111827)](https://www.crewai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A human-in-the-loop emergency IVR decision-support application for Cadent Gas advisers. The app verifies caller transcripts, extracts dispatch signals, runs a sequential three-agent CrewAI workflow, verifies network guidance through web search, and writes a complete local audit record.

> [!IMPORTANT]
> This project is a demonstration and operational decision-support prototype. It does not replace emergency procedures, qualified advisers, or official Cadent systems. If someone smells gas, they should leave the property, avoid ignition sources, and call the National Gas Emergency Service on **0800 111 999** from a safe location.

## Key Features

- **Human verification** — advisers can review and correct ASR text, including postcodes and locations.
- **Sequential multi-agent workflow** — Assistant, Web Search Assistant, and Entry Agent run with CrewAI in order.
- **Live Streamlit status** — each agent stage becomes visible as its task completes.
- **Safety SOP retrieval** — a local custom CrewAI tool ranks three embedded Cadent policy documents.
- **Official guidance search** — Serper performs a web search for Cadent emergency contact and regional information.
- **Call-signal extraction** — identifies priority, location, source, and Priority Services Register-style risk indicators.
- **Audit logging** — saves the complete verified transcript and both agent responses to `answers.txt`.
- **Accessible interface** — responsive layout, keyboard focus indicators, status signals, high-contrast styling, and labelled controls.
- **CRM hand-off simulation** — stores a CRM ticket reference in the UI and labels the local log as linked; no CRM API integration is implemented.

## Architecture

```text
Caller transcript / ASR output
        |
        v
Streamlit human verification gate
        |
        v
[1] Assistant + HybridPolicyRetrieverTool
        |  - Ranks the local SOP corpus
        |  - Produces confirmed details and safety steps
        v
[2] Web Search Assistant + SerperDevTool
        |  - Searches for Cadent emergency guidance
        |  - Verifies the 0800 111 999 contact
        v
[3] Entry Agent + WriteEmergencyDispatchLog
        |
        v
Deterministic write to answers.txt
        |
        v
Streamlit results, audit download, and CRM hand-off placeholder
```

## Repository Structure

```text
.
├── app.py             # Streamlit UI, transcript verification, signal extraction, and crew callbacks
├── agents.py          # Pydantic audit model and three-agent CrewAI orchestration
├── tools.py           # SOP corpus, policy retriever, and answers.txt persistence tools
├── requirements.txt   # Python dependency declarations
├── answers.txt        # Latest generated dispatch and audit record
├── .env               # Local environment-key template
├── .gitignore         # Python and local-development exclusions
├── LICENSE            # MIT license
└── README.md          # Project documentation
```

## Technology Stack

| Component | Purpose |
|---|---|
| Python 3.10+ | Runtime |
| Streamlit | Adviser-facing interface and live result panels |
| CrewAI | Sequential multi-agent orchestration |
| CrewAI Tools | Serper web-search integration |
| Pydantic | Structured Entry Agent audit response |
| OpenAI API | `gpt-4o-mini` model used by CrewAI agents |
| Serper API | Web verification for Cadent and regional guidance |
| python-dotenv | Local `.env` loading |

## Prerequisites

- Python 3.10 or newer
- An OpenAI API key
- A Serper API key
- Internet access for model and web-search calls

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

### 4. Configure environment variables

Create or update `.env`:

```dotenv
OPENAI_API_KEY=your-openai-api-key
SERPER_API_KEY=your-serper-api-key
```

The application also accepts system environment variables:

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

> [!WARNING]
> Never commit real API credentials. The current `.env` file is a placeholder template and should not contain a live key.

### 5. Run the application

```bash
streamlit run app.py
```

Open the URL printed by Streamlit, usually `http://localhost:8501`.

## Using the Application

1. Review or correct the caller transcript in the left-hand panel.
2. Confirm that the postcode and location details have been verified.
3. Select **Approve & Run Crew**.
4. Watch the sequential agent cards update in the right-hand panel.
5. Review the complete audit record in the **answers.txt** tab.
6. Download `answers.txt` from the sidebar if needed.
7. Optionally enter a CRM ticket ID in the CRM tab.

Two demonstration call feeds are available in the sidebar:

- Kitchen smell inside a Birmingham property
- Street meter smell in Coventry

## Environment Variables

| Variable | Required | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | Yes | Runs the CrewAI agents with `gpt-4o-mini` |
| `SERPER_API_KEY` | Yes | Enables the Serper web-search tool |

The Streamlit sidebar reports whether both variables are detected. Crew execution is blocked unless both keys are present.

## Audit Record

A successful Entry Agent callback writes the latest record to `answers.txt` with:

- Execution timestamp
- Human-verified caller transcript
- Assistant safety and intake response
- Web Search Assistant network-verification response

The file is overwritten for each run. It is a local demonstration artifact, not a transactional or versioned audit database.

## Safety and Operational Notes

- Treat all model and search output as draft decision support requiring adviser verification.
- Do not encourage a caller to enter or remain in a hazardous property.
- Confirm official local procedures before operational deployment.
- Use only approved SOP content and authorised data sources.
- The application is not a substitute for emergency dispatch or real-time incident management systems.
- Conduct legal, privacy, accessibility, data-retention, and information-security reviews before production use.

## Current Limitations

- `answers.txt` is overwritten rather than appended or persisted in a database.
- The CRM integration is UI-only; it does not attach or transmit files.
- Model and web-search responses are nondeterministic.
- Search results and safety guidance require human verification.
- The SOP corpus is embedded in Python rather than managed through a versioned policy system.
- Streamlit state is in-memory and has no production authentication or role management.
- No automated test suite or CI workflow is included in the current repository.
- `.env` must not contain real credentials when committed.

## Development Checks

```bash
python -m compileall app.py agents.py tools.py
streamlit run app.py
```

Before production deployment, consider adding:

- A test suite for signal extraction, SOP scoring, crew callbacks, and audit file generation
- Pinned dependency lock files and isolated deployment environments
- CI workflows for linting and tests
- Secret-manager integration
- Authenticated, role-based access
- A real CRM or incident-management adapter
- Append-only audit storage with retention policies
- Versioned SOP management and approval workflows
- Provider fallback and resilient error handling
- Deterministic safety-rule validation outside the language model

## Contributing

1. Fork the repository.
2. Create a focused feature branch.
3. Add or update tests for behavioural changes.
4. Run the development checks above.
5. Open a pull request with UI and operational impact described clearly.

## License

This project is licensed under the [MIT License](LICENSE).

## Disclaimer

Cadent Emergency IVR Co-Pilot is an independent demonstration project unless explicitly approved and deployed by Cadent or an authorised operator. Cadent trademarks and emergency guidance remain subject to their official policies and service updates.
