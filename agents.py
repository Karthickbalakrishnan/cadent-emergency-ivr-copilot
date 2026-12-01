import os
from datetime import datetime
from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process
from tools import (
    LATEST_RUN_BUFFER,
    search_cadent_sop,
    resilient_cadent_web_search,
    write_emergency_dispatch_log,
    save_full_dispatch_record,
)


class DispatchAuditRecord(BaseModel):
    ticket_id: str = Field(..., description="Cadent emergency CRM reference ticket ID")
    timestamp: str = Field(..., description="Timestamp of dispatch audit")
    postcode: str = Field(..., description="Advisor-verified UK postcode or locality")
    priority_level: str = Field(..., description="Triage severity classification")
    hitl_verified: bool = Field(..., description="Whether a human advisor verified the transcript")
    query: str = Field(..., description="Advisor-verified caller transcript or query")
    file_saved: bool = Field(..., description="True once answers.txt is written")
    confirmation_message: str = Field(..., description="Concise confirmation of dispatch audit log")


def run_support_crew_streaming(
    verified_query: str,
    postcode: str,
    priority_level: str,
    hitl_verified: bool,
    on_step1_ui,
    on_step2_ui,
    on_step3_ui,
):
    """
    Executes the 3-agent sequential CrewAI pipeline with progressive UI callbacks,
    try-except fault tolerance, and complete auditor-grade Pydantic logging.
    """
    if not os.getenv("OPENAI_API_KEY"):
        raise EnvironmentError("OPENAI_API_KEY is missing. Set it in your .env or terminal environment.")

    fast_llm = "gpt-4o-mini"
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    LATEST_RUN_BUFFER["query"] = verified_query
    LATEST_RUN_BUFFER["postcode"] = postcode
    LATEST_RUN_BUFFER["priority_level"] = priority_level
    LATEST_RUN_BUFFER["hitl_verified"] = hitl_verified
    LATEST_RUN_BUFFER["assistant_answer"] = ""
    LATEST_RUN_BUFFER["web_search_answer"] = ""

    # Agent 1: Assistant
    assistant_agent = Agent(
        role="Assistant",
        goal="Extract confirmed caller details, give complete gas leak safety steps, and list missing intake fields.",
        backstory="Senior Cadent Gas Emergency AI Co-Pilot working alongside a human advisor.",
        tools=[search_cadent_sop],
        llm=fast_llm,
        max_iter=3,
        verbose=False,
        allow_delegation=False,
    )

    # Agent 2: Web Search Assistant
    web_search_agent = Agent(
        role="Web Search Assistant",
        goal="Verify official Cadent Gas emergency contacts and live regional guidance with offline resilience.",
        backstory="Gas Network Operations Analyst providing concise, verified web guidance.",
        tools=[resilient_cadent_web_search],
        llm=fast_llm,
        max_iter=3,
        verbose=False,
        allow_delegation=False,
    )

    # Agent 3: Entry Agent
    entry_agent = Agent(
        role="Entry Agent",
        goal="Save the complete verified caller query, metadata, and both agent answers into answers.txt.",
        backstory="Emergency Dispatch Records Officer ensuring full audit compliance in answers.txt.",
        tools=[write_emergency_dispatch_log],
        llm=fast_llm,
        max_iter=2,
        verbose=False,
        allow_delegation=False,
    )

    def handle_task1_complete(task_output):
        raw_text = getattr(task_output, "raw", str(task_output)).strip()
        LATEST_RUN_BUFFER["assistant_answer"] = raw_text
        on_step1_ui(raw_text)

    def handle_task2_complete(task_output):
        raw_text = getattr(task_output, "raw", str(task_output)).strip()
        LATEST_RUN_BUFFER["web_search_answer"] = raw_text
        on_step2_ui(raw_text)

    def handle_task3_complete(task_output):
        save_full_dispatch_record(
            query=LATEST_RUN_BUFFER["query"],
            assistant_answer=LATEST_RUN_BUFFER["assistant_answer"],
            web_search_answer=LATEST_RUN_BUFFER["web_search_answer"],
            postcode=LATEST_RUN_BUFFER["postcode"],
            priority_level=LATEST_RUN_BUFFER["priority_level"],
            hitl_verified=LATEST_RUN_BUFFER["hitl_verified"],
        )
        on_step3_ui()

    task_direct_answer = Task(
        description=(
            f"Verified transcript: '{verified_query}' (Postcode: {postcode}, Priority: {priority_level})\n"
            f"1. Call `HybridPolicyRetrieverTool` once.\n"
            f"2. Write 3 complete, well-structured sections (never truncate mid-sentence):\n"
            f"   - **Confirmed Details:** Postcode/Area, Smell Location, PSR/Risk\n"
            f"   - **Immediate Safety Steps:** Complete numbered steps to relay now\n"
            f"   - **Missing Details to Ask:** Only fields not yet stated"
        ),
        expected_output="Complete confirmed details, numbered safety steps, and missing intake fields.",
        agent=assistant_agent,
        callback=handle_task1_complete,
    )

    task_web_answer = Task(
        description=(
            f"Call `ResilientWebSearchTool` once for Cadent Gas emergency 0800 111 999 and regional advice for: '{verified_query}'.\n"
            f"Summarize verified contacts and regional guidance in complete sentences."
        ),
        expected_output="Complete verified Cadent Gas contact and regional guidance.",
        agent=web_search_agent,
        callback=handle_task2_complete,
    )

    task_log_and_return = Task(
        description=(
            f"Call `WriteEmergencyDispatchLog` with confirmation_note='Audit logged at {now_iso} for {postcode}', "
            f"then return the structured DispatchAuditRecord."
        ),
        expected_output="Structured DispatchAuditRecord confirming answers.txt has been saved.",
        agent=entry_agent,
        context=[task_direct_answer, task_web_answer],
        output_pydantic=DispatchAuditRecord,
        callback=handle_task3_complete,
    )

    support_crew = Crew(
        agents=[assistant_agent, web_search_agent, entry_agent],
        tasks=[task_direct_answer, task_web_answer, task_log_and_return],
        process=Process.sequential,
        verbose=False,
    )

    try:
        result = support_crew.kickoff()
        return result, LATEST_RUN_BUFFER["assistant_answer"], LATEST_RUN_BUFFER["web_search_answer"]
    except Exception as exc:
        fallback_ans1 = LATEST_RUN_BUFFER["assistant_answer"] or (
            "**Immediate Safety Steps (Offline Emergency Fallback):**\n"
            "1. Open all doors and windows immediately.\n"
            "2. Turn off gas at the Emergency Control Valve (ECV) unless in a cellar.\n"
            "3. Do NOT use electrical switches, matches, or naked flames.\n"
            "4. Evacuate property and call 0800 111 999."
        )
        fallback_ans2 = LATEST_RUN_BUFFER["web_search_answer"] or (
            f"Live verification interrupted ({type(exc).__name__}). "
            "National Gas Emergency Service 24/7 line: 0800 111 999."
        )
        save_full_dispatch_record(
            query=verified_query,
            assistant_answer=fallback_ans1,
            web_search_answer=fallback_ans2,
            postcode=postcode,
            priority_level=priority_level,
            hitl_verified=hitl_verified,
        )
        raise RuntimeError(f"Crew pipeline failed safely (fallback logged to answers.txt): {exc}") from exc
