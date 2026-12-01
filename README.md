# Cadent Emergency IVR Co-Pilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/) [![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-111827)](https://www.crewai.com/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A human-in-the-loop emergency triage application for Cadent Gas call advisers. It verifies caller transcripts, extracts key dispatch signals, retrieves internal safety guidance, checks official network information, and creates an audit record.

> [!IMPORTANT]
> This application provides operational decision support and must not replace emergency procedures or a human adviser. In a gas emergency, occupants should leave the property and call the **National Gas Emergency Service on 0800 111 999**.

## Features

- **Human verification gate** — advisers can correct ASR-recognized postcodes and locations before processing.
- **Live three-agent workflow** — a CrewAI sequential crew streams its outputs as each stage completes.
- **Safety protocol retrieval** — a custom tool scores and retrieves relevant internal SOP guidance.
- **Network verification** — Serper searches for official Cadent and regional emergency guidance.
- **Call-signal extraction** — identifies priority, location, source, and Priority Services Register risk indicators.
- **Audit logging** — saves the verified transcript and both assistant responses to `answers.txt`.
- **Accessible Streamlit interface** — responsive workspace, visible focus states, status indicators, and high-contrast enterprise styling.
- **CRM hand-off placeholder** — includes a ticket reference field and local attachment workflow. It does not call a real CRM API.

## Agent Workflow

```text
Verified caller transcript
        │
        ▼
1. Assistant
   ├─ Retrieves relevant SOP guidance
   ├─ Confirms postcode, location, and risk details
   └─ Produces immediate safety and intake recommendations
        │
        ▼
2. Web Search Assistant
   └─ Verifies the 0800 111 999 emergency contact and regional guidance
        │
        ▼
3. Entry Agent
   └─ Writes the verified transcript and agent answers to answers.txt
        │
        ▼
Streamlit output, audit download, and CRM hand-off
```

## Technology

| Component | Purpose |
|---|---|
| Python 3.10+ | Application runtime |
| Streamlit | Adviser-facing interface and live result panels |
| CrewAI | Sequential multi-agent orchestration |
| Pydantic | Structured dispatch audit schema |
| OpenAI API | Language model used by CrewAI agents |
| Serper / CrewAI Tools | Official web-search verification |

## Repository Structure

```text
.
├── app.py        # Streamlit UI, Pydantic model, agents, tools, and crew execution
├── answers.txt   # Most recently generated dispatch/audit record
├── README.md     # Project documentation
├── LICENSE       # MIT license
└── .gitignore    # Python, virtual environment, and Streamlit exclusions
```

## Quick Start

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

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

There is currently no `requirements.txt` or package manifest in the repository. Install the direct imports manually:

```bash
pip install streamlit pydantic crewai crewai-tools
```

For reproducible deployments, pin compatible versions before production use.

### 4. Configure API keys

Set the required environment variables:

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

Alternatively, configure secrets for Streamlit. Because the application reads only `os.getenv`, secrets must be mapped into environment variables or loaded before `app.py` starts.

Never commit API keys or expose them in the browser.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, typically `http://localhost:8501`.

## Using the Application

1. Review or correct the caller transcript in the left-hand workspace.
2. Confirm that the postcode and location have been verified.
3. Select **Approve & Run Crew**.
4. Watch the Assistant and Web Search Assistant outputs stream sequentially.
5. Download the generated `answers.txt` from the sidebar or review it in the application.
6. Enter a CRM ticket reference in the CRM tab when preparing an operational hand-off.

The sidebar also contains two sample call feeds:

- Kitchen leak in Birmingham
- Street meter smell in Coventry

## Environment Variables

| Variable | Required | Purpose |
|---|---:|---|
| `OPENAI_API_KEY` | Yes | Runs the CrewAI agents with `gpt-4o-mini` |
| `SERPER_API_KEY` | Yes | Enables `SerperDevTool` network searches |

The interface shows whether both keys are detected. Execution is blocked until both are available.

## Audit Record

Successful execution overwrites `answers.txt` with:

- Timestamp and record heading
- Adviser-verified caller transcript
- Assistant safety protocol and intake output
- Web Search Assistant network-verification output

The file is generated by `WriteEmergencyDispatchLog` and can be downloaded through Streamlit. Its current implementation is suitable for a local demonstration rather than an audited enterprise archive because it uses a single shared file and no append-only retention, encryption, or identity controls.

## Safety and Operational Considerations

- Treat generated responses as draft decision support, not authoritative instructions.
- Keep a human adviser in the approval workflow.
- Confirm the caller's full postcode, premises details, occupant risks, and symptoms.
- Never encourage entry into, or switching at, a potentially hazardous area.
- Configure and review official safety guidance before operational use.
- Add legal, accessibility, data-retention, and information-security review for production deployment.

## Current Limitations

- No dependency manifest or lock file is included.
- No automated test suite or CI workflow is currently present.
- The CRM tab only records a reference in the UI; it does not integrate with a CRM API.
- `answers.txt` is overwritten rather than appended or retained as a structured audit database.
- Search and model responses are nondeterministic and require human verification.
- Safety guidance is embedded in `app.py` and should be managed by authorized operational owners.
- Streamlit sessions are in-memory; no persistent call or user-management system is configured.

## Development

Suggested checks before extending the project:

```bash
python -m compileall app.py
streamlit run app.py
```

Recommended production additions include:

- `requirements.txt` or `pyproject.toml`
- API key and secret-management validation
- Unit and integration tests
- CI workflow
- Structured audit storage
- Authenticated, role-based access
- Real CRM integration
- Versioned SOP and safety-policy management
- Error handling and provider fallback policies

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make your changes with clear, focused commits.
4. Test the Streamlit application with both API keys configured.
5. Open a pull request describing the operational and UI impact.

## License

This project is licensed under the [MIT License](LICENSE).

## Disclaimer

Cadent Emergency IVR Co-Pilot is a demonstration and decision-support prototype. It is not an official Cadent system unless explicitly deployed and approved by the relevant organisation. It must not be relied upon as the sole source of emergency safety instructions.
