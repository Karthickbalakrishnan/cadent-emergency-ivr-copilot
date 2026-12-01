import os
import re
import json
from datetime import datetime
from crewai.tools import tool
from crewai_tools import SerperDevTool

# ---------------------------------------------------------
# Internal Cadent Gas Policy Corpus (Offline-First Resilience)
# ---------------------------------------------------------
CADENT_SOP_DOCUMENTS = [
    {
        "code": "SOP-001",
        "title": "Immediate Smell Gas Evacuation & Hazard Prevention",
        "keywords": ["smell", "gas", "leak", "kitchen", "hallway", "indoors", "fumes", "hissing"],
        "content": (
            "1. Open all doors and windows immediately to ventilate the property.\n"
            "2. Turn off the gas supply at the Emergency Control Valve (ECV) next to the gas meter, "
            "UNLESS the meter is in a basement or cellar.\n"
            "3. Do NOT operate electrical switches, smoke, or use naked flames.\n"
            "4. Evacuate all occupants immediately and wait outside in fresh air."
        ),
    },
    {
        "code": "SOP-002",
        "title": "Smart Ambient Intake & Missing Details Check",
        "keywords": ["address", "postcode", "elderly", "mother", "child", "vulnerable", "medical", "location"],
        "content": (
            "Confirm these dispatch fields (only ask for what is missing):\n"
            "- Full UK Postcode & House/Flat Number\n"
            "- Exact location of smell (indoors, meter box, street)\n"
            "- Medical symptoms check (headaches, dizziness, nausea)\n"
            "- Priority Services Register (PSR) flags (elderly, infants, medical needs)"
        ),
    },
    {
        "code": "SOP-003",
        "title": "National Gas Emergency Service & Cadent Network",
        "keywords": ["number", "phone", "call", "0800", "engineer", "dispatch", "cadent", "emergency"],
        "content": (
            "National Gas Emergency Service 24/7 Free Phone: 0800 111 999.\n"
            "Cadent Gas serves 11 million homes across North West, West Midlands, East Midlands, "
            "South Yorkshire, East of England, and North London."
        ),
    },
]

LATEST_RUN_BUFFER = {
    "query": "",
    "postcode": "Pending",
    "priority_level": "P1 — Indoor Hazard",
    "hitl_verified": True,
    "assistant_answer": "",
    "web_search_answer": "",
}


def save_full_dispatch_record(
    query: str,
    assistant_answer: str,
    web_search_answer: str,
    postcode: str = "Pending",
    priority_level: str = "P1 — Indoor Hazard",
    hitl_verified: bool = True,
) -> str:
    """Deterministically writes the complete, untruncated outputs to answers.txt."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = (
        f"====================================================================\n"
        f"CADENT GAS EMERGENCY DISPATCH & AUDIT RECORD | {timestamp}\n"
        f"====================================================================\n"
        f"PRIORITY LEVEL : {priority_level}\n"
        f"POSTCODE / AREA: {postcode}\n"
        f"HITL VERIFIED  : {hitl_verified}\n"
        f"--------------------------------------------------------------------\n"
        f"VERIFIED CALLER TRANSCRIPT / QUERY:\n{query.strip()}\n\n"
        f"--------------------------------------------------------------------\n"
        f"[1. ASSISTANT ANSWER — SAFETY PROTOCOL & INTAKE]\n"
        f"--------------------------------------------------------------------\n"
        f"{assistant_answer.strip()}\n\n"
        f"--------------------------------------------------------------------\n"
        f"[2. WEB SEARCH ASSISTANT ANSWER — NETWORK VERIFICATION]\n"
        f"--------------------------------------------------------------------\n"
        f"{web_search_answer.strip()}\n"
        f"====================================================================\n"
    )
    with open("answers.txt", "w", encoding="utf-8") as f:
        f.write(log_entry)
    return "Successfully saved full untruncated transcript and both agent answers to answers.txt"


def sync_to_cadent_crm(ticket_id: str, audit_payload: dict) -> dict:
    """
    Production-ready CRM Integration Adapter Interface.
    Persists structured dispatch payloads to `crm_dispatch_queue.json` (mocking SAP/Salesforce webhook).
    """
    record = {
        "crm_ticket_id": ticket_id,
        "synced_at": datetime.now().isoformat(),
        "status": "DISPATCH_QUEUED",
        "payload": audit_payload,
    }
    with open("crm_dispatch_queue.json", "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    return record


@tool("HybridPolicyRetrieverTool")
def search_cadent_sop(query: str) -> str:
    """Retrieves matching Cadent Gas Standard Operating Procedures (SOP-001 to SOP-003)."""
    query_tokens = set(re.findall(r"\w+", query.lower()))
    scored_docs = []
    for doc in CADENT_SOP_DOCUMENTS:
        doc_tokens = set(doc["keywords"]) | set(re.findall(r"\w+", doc["content"].lower()))
        overlap = len(query_tokens.intersection(doc_tokens))
        scored_docs.append((overlap, doc))

    scored_docs.sort(key=lambda x: x[0], reverse=True)
    return "\n\n".join(
        f"[{doc['code']} — {doc['title']}]\n{doc['content']}" for _, doc in scored_docs[:3]
    )


@tool("ResilientWebSearchTool")
def resilient_cadent_web_search(search_query: str) -> str:
    """
    Queries SerperDevTool for live Cadent Gas emergency advisories with fault-tolerant
    try-except fallback so emergency calls never fail due to API rate limits or network outages.
    """
    if not os.getenv("SERPER_API_KEY"):
        return (
            "[OFFLINE FALLBACK — SERPER_API_KEY NOT CONFIGURED]\n"
            "Official National Gas Emergency Service 24/7 Line: 0800 111 999.\n"
            "Cadent Gas Regional Emergency Dispatch remains active across West Midlands, "
            "North West, East Midlands, South Yorkshire, East of England, and North London."
        )
    try:
        serper = SerperDevTool(n_results=3)
        raw_results = serper.run(search_query=search_query)
        return str(raw_results)
    except Exception as exc:
        return (
            f"[LIVE SEARCH DEGRADED — FALLBACK PROTOCOL ACTIVE ({type(exc).__name__})]\n"
            "Live web lookup encountered an API limit/timeout. Verified offline Cadent emergency guidance:\n"
            "- Call National Gas Emergency Service immediately on 0800 111 999 (24/7 free).\n"
            "- Keep doors/windows open, turn off ECV if safe, and await Cadent Gas field engineer."
        )


@tool("WriteEmergencyDispatchLog")
def write_emergency_dispatch_log(confirmation_note: str) -> str:
    """
    Persists the complete, untruncated caller transcript, Assistant answer,
    and Web Search Assistant answer from the run buffer into answers.txt.
    """
    return save_full_dispatch_record(
        query=LATEST_RUN_BUFFER["query"],
        assistant_answer=LATEST_RUN_BUFFER["assistant_answer"],
        web_search_answer=LATEST_RUN_BUFFER["web_search_answer"],
        postcode=LATEST_RUN_BUFFER["postcode"],
        priority_level=LATEST_RUN_BUFFER["priority_level"],
        hitl_verified=LATEST_RUN_BUFFER["hitl_verified"],
    )
