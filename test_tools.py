import os
import tempfile
from tools import (
    search_cadent_sop,
    resilient_cadent_web_search,
    save_full_dispatch_record,
)


def test_search_cadent_sop_matches_indoor_gas_leak():
    """Verify HybridPolicyRetrieverTool retrieves SOP-001 & 0800 111 999 for indoor gas smell."""
    result = search_cadent_sop.run("strong smell of gas near kitchen meter in Birmingham B15")
    assert "SOP-001" in result, "Expected SOP-001 evacuation protocol in retrieved SOPs"
    assert "Emergency Control Valve" in result, "Expected ECV instructions in SOP output"
    assert "0800 111 999" in result, "Expected national emergency number in SOP output"


def test_resilient_web_search_offline_fallback(monkeypatch=None):
    """Verify ResilientWebSearchTool degrades gracefully when SERPER_API_KEY is missing."""
    original_key = os.environ.pop("SERPER_API_KEY", None)
    try:
        fallback_response = resilient_cadent_web_search.run("Cadent Gas emergency Birmingham B15")
        assert "OFFLINE FALLBACK" in fallback_response, "Expected offline fallback banner when key is missing"
        assert "0800 111 999" in fallback_response, "Expected emergency hotline in offline fallback"
    finally:
        if original_key is not None:
            os.environ["SERPER_API_KEY"] = original_key


def test_save_full_dispatch_record_writes_complete_audit():
    """Verify thread-safe audit writer persists full untruncated fields."""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_cwd = os.getcwd()
        os.chdir(tmpdir)
        try:
            msg = save_full_dispatch_record(
                query="Smell gas in kitchen B15",
                assistant_answer="1. Open windows. 2. Turn off ECV.",
                web_search_answer="Call 0800 111 999 immediately.",
                postcode="Birmingham (B15)",
                priority_level="P1 — Indoor Hazard",
                hitl_verified=True,
            )
            assert "Successfully appended" in msg
            with open("answers.txt", "r", encoding="utf-8") as f:
                content = f.read()
            assert "Birmingham (B15)" in content
            assert "HITL VERIFIED  : True" in content
            assert "1. Open windows. 2. Turn off ECV." in content
            assert "Call 0800 111 999 immediately." in content
        finally:
            os.chdir(original_cwd)


if __name__ == "__main__":
    test_search_cadent_sop_matches_indoor_gas_leak()
    test_resilient_web_search_offline_fallback()
    test_save_full_dispatch_record_writes_complete_audit()
    print("✅ ALL 3 UNIT TESTS PASSED!")
