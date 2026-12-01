import os
import re
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from agents import run_support_crew_streaming
from tools import sync_to_cadent_crm

load_dotenv()

# ---------------------------------------------------------
# 1. Page Configuration & Enterprise Cadent WCAG 2.2 AA CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="Cadent — Emergency IVR Co-Pilot | CrewAI",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

CADENT_UI_CSS = """
<style>
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    .stDeployButton,
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2rem !important;
    }
    .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 2rem !important;
        max-width: 1200px !important;
    }
    html, body, [class*="css"] {
        font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
        color: #1E293B;
        line-height: 1.55;
    }
    .stApp { background-color: #F8FAFC; }
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .block-container { padding-top: 1.35rem !important; }
    button:focus-visible, textarea:focus-visible, input:focus-visible {
        outline: 3px solid #0F172A !important;
        outline-offset: 2px !important;
    }
    .stButton > button {
        min-height: 44px !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        border: 1px solid #CBD5E1 !important;
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        border-color: #E84E0F !important;
        color: #E84E0F !important;
        background-color: #FFF7ED !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #D93800 0%, #E84E0F 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 2px 6px rgba(217, 56, 0, 0.25) !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #B82E00 0%, #D93800 100%) !important;
        color: #FFFFFF !important;
    }
    .brand-shell {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        margin-bottom: 1.15rem;
    }
    .brand-top-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.85rem 1.4rem;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .brand-left { display: flex; align-items: center; gap: 0.8rem; }
    .cadent-title { font-size: 1.75rem; font-weight: 800; color: #E84E0F; letter-spacing: -0.03em; line-height: 1.05; }
    .cadent-sub { font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.04em; }
    .hotline-badge {
        background-color: #FFF5F2;
        border: 1px solid #FDBA74;
        color: #9A3412;
        padding: 0.45rem 0.95rem;
        border-radius: 8px;
        font-size: 0.86rem;
        font-weight: 600;
    }
    .hotline-badge strong { color: #C2410C; font-size: 0.94rem; }
    .cadent-banner {
        background: linear-gradient(90deg, #D93800 0%, #E84E0F 55%, #F39200 100%);
        padding: 0.9rem 1.4rem;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .cadent-banner-title { font-size: 1.15rem; font-weight: 700; color: #FFFFFF; }
    .cadent-banner-flow { font-size: 0.84rem; font-weight: 600; color: rgba(255, 255, 255, 0.95); }
    .status-pill {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.42rem 0.72rem;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.45rem;
    }
    .status-ok { background-color: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; }
    .status-err { background-color: #FEF2F2; color: #991B1B; border: 1px solid #FECACA; }
    .status-warn { background-color: #FFFBEB; color: #92400E; border: 1px solid #FDE68A; }
    .core-digest-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #E84E0F;
        border-radius: 8px;
        padding: 0.7rem 0.85rem;
        margin-bottom: 0.75rem;
    }
    .core-digest-row { font-size: 0.82rem; color: #1E293B; padding: 0.25rem 0; border-bottom: 1px dashed #E2E8F0; }
    .core-digest-row:last-child { border-bottom: none; }
    .core-digest-label { font-weight: 700; color: #475569; display: inline-block; min-width: 76px; }
    .ambient-badge {
        display: inline-block;
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #6EE7B7;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        margin-right: 0.35rem;
        margin-bottom: 0.4rem;
    }
    .hitl-badge {
        display: inline-block;
        background-color: #EFF6FF;
        color: #1E40AF;
        border: 1px solid #93C5FD;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        margin-bottom: 0.4rem;
    }
    .hitl-badge.edited { background-color: #FEF3C7; color: #92400E; border-color: #FCD34D; }
    .asr-diff-note {
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-radius: 6px;
        padding: 0.45rem 0.7rem;
        font-size: 0.8rem;
        color: #92400E;
        margin-bottom: 0.55rem;
    }
    .stTextArea textarea, .stTextInput input {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
        font-size: 0.95rem !important;
        color: #0F172A !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus { border-color: #E84E0F !important; }
    .result-header-orange {
        background-color: #FFF7ED;
        border: 1px solid #FED7AA;
        border-left: 5px solid #E84E0F;
        color: #9A3412;
        padding: 0.6rem 0.95rem;
        border-radius: 8px 8px 0 0;
        font-weight: 700;
        font-size: 0.86rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .result-header-slate {
        background-color: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1E293B;
        color: #0F172A;
        padding: 0.6rem 0.95rem;
        border-radius: 8px 8px 0 0;
        font-weight: 700;
        font-size: 0.86rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .stream-pending-card {
        background-color: #FFFFFF;
        border: 1px dashed #CBD5E1;
        border-radius: 8px;
        padding: 0.9rem 1rem;
        color: #475569;
        font-size: 0.88rem;
        margin-bottom: 0.75rem;
    }
</style>
"""
st.markdown(CADENT_UI_CSS, unsafe_allow_html=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

DEFAULT_RAW_ASR = (
    "I just walked into my house in Birmingham B50 and there is a strong smell of gas "
    "near the kitchen meter. My elderly mother lives with me. What should I do right now?"
)

if "raw_asr_transcript" not in st.session_state:
    st.session_state["raw_asr_transcript"] = DEFAULT_RAW_ASR
if "ivr_query" not in st.session_state:
    st.session_state["ivr_query"] = DEFAULT_RAW_ASR


def extract_sorted_signals(transcript: str) -> dict:
    """Extracts structured triage signals from the verified transcript without duplicating prose."""
    text = transcript.strip()
    if not text:
        return {"Priority": "Pending", "Location": "—", "Source": "—", "PSR / Risk": "—"}

    high_risk = ["strong smell", "indoors", "kitchen", "hallway", "dizzy", "headache", "hissing"]
    priority = "P1 — Indoor Hazard" if any(t in text.lower() for t in high_risk) else "P2 — External Check"

    postcode_match = re.search(r"\b([A-Z]{1,2}\d{1,2}[A-Z]?)\b", text.upper())
    city_match = re.search(r"\b(Birmingham|Coventry|Leicester|Manchester|London|Leeds|Nottingham)\b", text, re.I)
    if city_match and postcode_match:
        location = f"{city_match.group(1).title()} ({postcode_match.group(1)})"
    elif postcode_match:
        location = f"Postcode {postcode_match.group(1)}"
    elif city_match:
        location = city_match.group(1).title()
    else:
        location = "Needs postcode"

    if "kitchen" in text.lower():
        source = "Kitchen meter"
    elif "hallway" in text.lower():
        source = "Indoor hallway"
    elif any(w in text.lower() for w in ["garden", "street", "outside"]):
        source = "Outside meter / street"
    else:
        source = "Unspecified"

    psr_flags = []
    if any(w in text.lower() for w in ["elderly", "mother", "father", "senior"]):
        psr_flags.append("Elderly occupant")
    if any(w in text.lower() for w in ["child", "baby", "infant"]):
        psr_flags.append("Young children")
    if any(w in text.lower() for w in ["dizzy", "headache", "nausea", "unwell"]):
        psr_flags.append("Medical symptoms")

    return {
        "Priority": priority,
        "Location": location,
        "Source": source,
        "PSR / Risk": ", ".join(psr_flags) if psr_flags else "Standard",
    }


def render_agent_card(slot, variant: str, title: str, badge_text: str, markdown_body: str):
    """Renders each agent card into a live Streamlit placeholder as soon as its task finishes."""
    header_class = "result-header-orange" if variant == "orange" else "result-header-slate"
    with slot.container():
        st.markdown(
            f'<div class="{header_class}"><span>{title}</span><span>{badge_text}</span></div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            st.markdown(markdown_body)


# Brand Header
st.markdown(
    """
    <div class="brand-shell" role="banner">
        <div class="brand-top-row">
            <div class="brand-left">
                <svg width="40" height="40" viewBox="0 0 44 44" fill="none" aria-hidden="true">
                    <rect width="44" height="44" rx="10" fill="#FFF3ED"/>
                    <path d="M22 7.5C22 7.5 12.5 16.5 12.5 24.5C12.5 29.75 16.75 34 22 34C27.25 34 31.5 29.75 31.5 24.5C31.5 16.5 22 7.5 22 7.5Z" fill="#E84E0F"/>
                    <path d="M22 16.5C22 16.5 17.2 21.2 17.2 25.4C17.2 28.05 19.35 30.2 22 30.2C24.65 30.2 26.8 28.05 26.8 25.4C26.8 21.2 22 16.5 22 16.5Z" fill="#F39200"/>
                </svg>
                <div>
                    <div class="cadent-title">Cadent</div>
                    <div class="cadent-sub">Your Gas Network</div>
                </div>
            </div>
            <div class="hotline-badge" role="region" aria-label="24/7 Gas Emergency Hotline">
                📞 Smell Gas? 24/7 National Emergency Line: <strong>0800 111 999</strong>
            </div>
        </div>
        <div class="cadent-banner">
            <div class="cadent-banner-title">Emergency IVR Co-Pilot — Human-in-the-Loop Triage</div>
            <div class="cadent-banner-flow">1. Assistant (SOP Triage) ➔ 2. Web Search Assistant (Network Check) ➔ 3. Entry Agent (answers.txt &amp; CRM)</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([1.05, 1.45], gap="large")

with left_col:
    with st.container(border=True):
        st.markdown("#### 🎙️ Call Transcript (Human-in-the-Loop)")
        is_edited_by_human = st.session_state["ivr_query"].strip() != st.session_state["raw_asr_transcript"].strip()
        if is_edited_by_human:
            st.markdown(
                '<span class="ambient-badge">● ASR STREAM</span>'
                '<span class="hitl-badge edited">✎ ADVISOR CORRECTED</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="asr-diff-note"><strong>Original ASR:</strong> “{st.session_state["raw_asr_transcript"]}”</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="ambient-badge">● ASR STREAM</span>'
                '<span class="hitl-badge">👤 VERIFY BEFORE DISPATCH</span>',
                unsafe_allow_html=True,
            )

        user_query = st.text_area(
            label="Correct any misheard postcode or location before running:",
            key="ivr_query",
            height=135,
        )
        hitl_approved = st.checkbox("I have verified the caller's postcode & details above", value=True)

        btn_c1, btn_c2 = st.columns([3, 1.2])
        with btn_c1:
            run_clicked = st.button(
                "🚨 Approve & Run Crew",
                type="primary",
                use_container_width=True,
                disabled=not hitl_approved,
            )
        with btn_c2:
            if st.button("Reset", use_container_width=True):
                st.session_state["ivr_query"] = st.session_state["raw_asr_transcript"]
                st.rerun()

signals = extract_sorted_signals(user_query)

with st.sidebar:
    st.markdown("### System Readiness")
    if OPENAI_API_KEY:
        st.markdown('<div class="status-pill status-ok"><span>OpenAI Key</span><span>● Loaded</span></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-pill status-err"><span>OpenAI Key</span><span>✕ Missing</span></div>', unsafe_allow_html=True)

    if SERPER_API_KEY:
        st.markdown('<div class="status-pill status-ok"><span>Serper Key</span><span>● Loaded</span></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-pill status-warn"><span>Serper Key</span><span>● Offline Fallback Ready</span></div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("### Extracted Call Signals")
    st.markdown(
        f"""
        <div class="core-digest-card" role="region" aria-label="Extracted Call Signals">
            <div class="core-digest-row"><span class="core-digest-label">Priority:</span> {signals['Priority']}</div>
            <div class="core-digest-row"><span class="core-digest-label">Location:</span> {signals['Location']}</div>
            <div class="core-digest-row"><span class="core-digest-label">Source:</span> {signals['Source']}</div>
            <div class="core-digest-row"><span class="core-digest-label">PSR / Risk:</span> {signals['PSR / Risk']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Switch Call Feed", expanded=False):
        if st.button("Call 1: Kitchen Leak (B50 → B15)", use_container_width=True):
            st.session_state["raw_asr_transcript"] = DEFAULT_RAW_ASR
            st.session_state["ivr_query"] = DEFAULT_RAW_ASR
            st.rerun()
        if st.button("Call 2: Street Meter Smell (CV1)", use_container_width=True):
            call_2 = (
                "I can smell gas outside near our front garden meter box on High Street in Coventry (CV1). "
                "Nobody feels dizzy yet, should I turn off the Emergency Control Valve?"
            )
            st.session_state["raw_asr_transcript"] = call_2
            st.session_state["ivr_query"] = call_2
            st.rerun()

    if os.path.exists("answers.txt"):
        st.divider()
        with open("answers.txt", "r", encoding="utf-8") as f:
            saved_log = f.read()
        st.download_button(
            label="📥 Download answers.txt",
            data=saved_log,
            file_name="answers.txt",
            mime="text/plain",
            use_container_width=True,
        )

with right_col:
    if run_clicked:
        if not OPENAI_API_KEY:
            st.error("Missing API Key: Set `OPENAI_API_KEY` in your `.env` or terminal environment variables before running.")
        elif not user_query.strip():
            st.warning("Enter or verify a caller transcript on the left before running.")
        else:
            start_time = datetime.now()
            verified_payload = user_query.strip()
            if is_edited_by_human:
                verified_payload = f"{verified_payload} [Advisor Verified & Corrected]"

            status_box = st.status("Streaming Sequential Crew Execution...", expanded=True)
            status_box.write("⏳ **Step 1 Active — Assistant** is retrieving SOPs & safety protocol...")

            slot_ans1 = st.empty()
            slot_ans2 = st.empty()

            slot_ans1.markdown(
                '<div class="stream-pending-card">⏳ <strong>1. Assistant</strong> is generating immediate safety instructions...</div>',
                unsafe_allow_html=True,
            )

            def on_step1_ui(raw_text: str):
                st.session_state["last_ans1"] = raw_text
                render_agent_card(
                    slot_ans1,
                    "orange",
                    "1. ASSISTANT — SAFETY PROTOCOL & INTAKE",
                    "● LIVE",
                    raw_text,
                )
                slot_ans2.markdown(
                    '<div class="stream-pending-card">⏳ <strong>2. Web Search Assistant</strong> is verifying official Cadent Gas &amp; regional emergency records...</div>',
                    unsafe_allow_html=True,
                )
                status_box.write("✅ **Step 1 Complete — Assistant** (streamed to UI)")

            def on_step2_ui(raw_text: str):
                st.session_state["last_ans2"] = raw_text
                render_agent_card(
                    slot_ans2,
                    "slate",
                    "2. WEB SEARCH ASSISTANT — NETWORK VERIFICATION",
                    "● LIVE",
                    raw_text,
                )
                status_box.write("✅ **Step 2 Complete — Web Search Assistant** (streamed to UI)")

            def on_step3_ui():
                status_box.write("✅ **Step 3 Complete — Entry Agent** (full audit saved to `answers.txt`)")

            try:
                crew_result, ans1, ans2 = run_support_crew_streaming(
                    verified_payload,
                    signals["Location"],
                    signals["Priority"],
                    hitl_approved,
                    on_step1_ui,
                    on_step2_ui,
                    on_step3_ui,
                )
                elapsed = (datetime.now() - start_time).total_seconds()
                status_box.update(
                    label=f"Completed in {elapsed:.1f}s — All 3 agents finished & saved answers.txt",
                    state="complete",
                    expanded=False,
                )
                st.session_state["last_ans1"] = ans1
                st.session_state["last_ans2"] = ans2
                st.session_state["last_elapsed"] = elapsed
                st.session_state["last_hitl_edited"] = is_edited_by_human
                st.session_state["crm_synced"] = None
                st.rerun()
            except Exception as e:
                status_box.update(label="Execution Failed", state="error")
                st.error(f"Crew Execution Error: {e}")

    elif "last_ans1" in st.session_state and "last_ans2" in st.session_state:
        hitl_note = " (Advisor Corrected)" if st.session_state.get("last_hitl_edited") else ""
        st.success(f"✅ Completed in {st.session_state.get('last_elapsed', 0):.1f}s{hitl_note} • Logged to `answers.txt`")

        tab_copilot, tab_log, tab_crm = st.tabs(["🛡️ Advisor Co-Pilot", "📄 answers.txt", "🔗 CRM Sync"])

        with tab_copilot:
            st.markdown(
                '<div class="result-header-orange"><span>1. ASSISTANT — SAFETY PROTOCOL &amp; INTAKE</span><span>✓ COMPLETE</span></div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(st.session_state["last_ans1"])

            st.markdown(
                '<div class="result-header-slate"><span>2. WEB SEARCH ASSISTANT — NETWORK VERIFICATION</span><span>✓ COMPLETE</span></div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(st.session_state["last_ans2"])

        with tab_log:
            if os.path.exists("answers.txt"):
                with open("answers.txt", "r", encoding="utf-8") as f:
                    st.code(f.read(), language="text")

        with tab_crm:
            with st.container(border=True):
                crm_ticket_id = st.text_input("CRM Ticket ID:", value="CAD-2026-8841")
                if st.button("📤 Dispatch Payload to Cadent CRM", type="primary"):
                    crm_record = sync_to_cadent_crm(
                        ticket_id=crm_ticket_id,
                        audit_payload={
                            "postcode": signals["Location"],
                            "priority": signals["Priority"],
                            "psr_risk": signals["PSR / Risk"],
                            "hitl_verified": True,
                            "verified_transcript": user_query.strip(),
                            "assistant_guidance": st.session_state["last_ans1"],
                            "network_verification": st.session_state["last_ans2"],
                        },
                    )
                    st.session_state["crm_synced"] = crm_record

                if st.session_state.get("crm_synced"):
                    st.success(f"✅ Queued in Cadent CRM (`crm_dispatch_queue.json`) under Ticket **{crm_ticket_id}**.")
                    st.json(st.session_state["crm_synced"])
    else:
        with st.container(border=True):
            st.markdown("#### 🛡️ Co-Pilot Output")
            st.caption("Verify the transcript on the left and click **Approve & Run Crew** to stream Output 1 (Assistant), Output 2 (Web Search Assistant), and `answers.txt` live.")
