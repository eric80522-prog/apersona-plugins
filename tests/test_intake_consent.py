"""The device receipt can point the owner to a paid consent without revealing a code."""

from pathlib import Path


def test_paid_receipt_keeps_the_job_and_costs_without_disclosing_a_code(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "plugin" / "scripts"))
    from apersona_intake import said

    receipt = {
        "jobId": "cloud-synthetic-job",
        "consentSha256": "read-hash",
        "files": [{"name": "note", "usable": 1}],
        "readableParts": 1,
        "estimate": {"amount": "0.10", "cap": "0.20"},
        "rulesOnly": {"question": "只整理規矩，最多 US$0.05", "consentSha256": "rules-hash"},
    }
    shown = said([receipt], {}, [], 0, 0)
    assert all(text in shown for text in ("cloud-synthetic-job", "US$0.10", "US$0.20", "US$0.05", "網站"))
    assert "確認碼" not in shown
    # Older servers could still send codes; neither one belongs in the AI's output.
    receipt["confirmCode"] = "9437"
    receipt["rulesOnly"]["confirmCode"] = "7528"
    assert said([receipt], {}, [], 0, 0) == shown
