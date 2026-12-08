"""The device receipt can point the owner to a paid consent without revealing a code."""

from pathlib import Path
from unittest.mock import Mock

from pytest import CaptureFixture, MonkeyPatch


def test_paid_receipt_keeps_the_job_and_costs_without_disclosing_a_code(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "plugin" / "scripts"))
    from apersona_intake import said

    receipt = {
        "jobId": "cloud-synthetic-job",
        "stage": "waiting",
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


def test_status_and_cancel_follow_the_sites_receipts_for_reading_and_workdocs(
    tmp_path: Path, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "plugin" / "scripts"))
    import apersona_intake as intake

    receipts = {
        "r": {"stage": "running", "done": 1, "total": 2},
        "w": {"workdoc": True, "answer": "agreed"},
        "c": {"stage": "credit_wait", "message": "這次還不能開始讀取。"},
    }
    intake.write_json(tmp_path / "uploads.json", {"answers": [{"jobId": job} for job in receipts]})
    monkeypatch.setattr(intake, "options", lambda: ("site", "persona", "key"))
    read = Mock(
        side_effect=[
            *receipts.values(),
            receipts["r"],
            receipts["w"],
            receipts["c"],
            {"fingerprints": ["r1"]},
            {"fingerprints": []},
        ]
    )
    monkeypatch.setattr(intake, "get", read)
    cancel = Mock(return_value={"message": "已停止"})
    monkeypatch.setattr(intake, "post_json", cancel)

    assert intake.status(tmp_path) == 0
    shown = capsys.readouterr().out
    assert "r：running，已讀 1／2 段" in shown and "w：agreed" in shown and "c：這次還不能開始讀取。" in shown
    assert intake.cancel(tmp_path) == 0
    assert [call.args[-1]["jobId"] for call in cancel.call_args_list] == ["r", "w"]
