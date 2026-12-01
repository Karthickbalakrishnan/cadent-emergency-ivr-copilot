import re
from datetime import datetime
from crewai.tools import tool

# ---------------------------------------------------------
# Internal Cadent Gas Policy Corpus (Zero Latency Lookup)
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

# Shared buffer to prevent LLM tool-call string truncation
LATEST_RUN_BUFFER = {
    "query": "",
    "assistant_answer": "",
    "web_search_answer": "",
}


def save_full_dispatch_record(query: str, assistant_answer: str, web_search_answer: str) -> str:
    """Deterministically writes the complete, untruncated outputs to answers.txt."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = (
        f"====================================================================\n"
        f"CADENT GAS EMERGENCY DISPATCH & CRM RECORD | {timestamp}\n"
        f"====================================================================\n"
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
    )
