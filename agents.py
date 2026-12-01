from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from tools import (
    LATEST_RUN_BUFFER,
    search_cadent_sop,
    write_emergency_dispatch_log,
    save_full_dispatch_record,
)


class DispatchAuditRecord(BaseModel):
    query: str = Field(..., description="Advisor-verified caller transcript or query")
    file_saved: bool = Field(..., description="True once answers.txt is written")
    confirmation_message: str = Field(..., description="Concise confirmation of dispatch log")


def run_support_crew_streaming(verified_query: str, on_step1_ui, on_step2_ui, on_step3_ui):
    """
    Executes the 3-agent sequential CrewAI pipeline with progressive callbacks
    and zero-truncation file persistence.
    """
    fast_llm = "gpt-4o-mini"
    web_search_tool = SerperDevTool(n_results=3)

    # Reset buffer for this run
    LATEST_RUN_BUFFER["query"] = verified_query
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
        goal="Search the web once for official Cadent Gas emergency contacts and live regional guidance.",
        backstory="Gas Network Operations Analyst providing concise, verified web guidance.",
        tools=[web_search_tool],
        llm=fast_llm,
        max_iter=3,
        verbose=False,
        allow_delegation=False,
    )

    # Agent 3: Entry Agent
    entry_agent = Agent(
        role="Entry Agent",
        goal="Save the complete verified caller query, Assistant answer, and Web Search answer into answers.txt.",
        backstory="Emergency Dispatch Records Officer ensuring complete audit logging in answers.txt.",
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
        # Guarantee full untruncated write even if LLM tool args were brief
        save_full_dispatch_record(
            query=LATEST_RUN_BUFFER["query"],
            assistant_answer=LATEST_RUN_BUFFER["assistant_answer"],
            web_search_answer=LATEST_RUN_BUFFER["web_search_answer"],
        )
        on_step3_ui()

    task_direct_answer = Task(
        description=(
            f"Verified transcript: '{verified_query}'\n"
            f"1. Call `HybridPolicyRetrieverTool` once.\n"
            f"2. Write 3 complete, well-structured sections (do not cut off mid-sentence):\n"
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
            f"Run ONE web search for Cadent Gas emergency 0800 111 999 and regional advice for: '{verified_query}'.\n"
            f"Provide complete, clear sentences summarizing official contacts and regional guidance."
        ),
        expected_output="Complete verified Cadent Gas contact and regional guidance.",
        agent=web_search_agent,
        callback=handle_task2_complete,
    )

    task_log_and_return = Task(
        description=(
            f"Call `WriteEmergencyDispatchLog` with confirmation_note='Dispatch audit verified for {verified_query}', "
            f"then return the structured confirmation."
        ),
        expected_output="Structured confirmation that answers.txt has been saved.",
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

    result = support_crew.kickoff()
    return result, LATEST_RUN_BUFFER["assistant_answer"], LATEST_RUN_BUFFER["web_search_answer"]
