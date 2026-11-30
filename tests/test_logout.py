"""Local credential removal failures must be visible after a logout attempt."""

from pathlib import Path


def test_logout_reports_that_the_local_credentials_could_not_be_removed(monkeypatch, tmp_path, capsys):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "plugin" / "scripts"))
    import apersona_login

    site = "https://example.com"
    credential_path = tmp_path / "credential"
    credential_path.mkdir()
    monkeypatch.setattr(apersona_login, "credentials_path", lambda: credential_path)
    monkeypatch.setattr(
        apersona_login, "read_credentials", lambda: {"site": site, "client_id": "id", "refresh": "example"}
    )
    monkeypatch.setattr(apersona_login, "_post", lambda *args, **kwargs: {"status": 200})

    assert apersona_login.main(["logout", "--site", site]) != 0
    output = capsys.readouterr().out
    assert "網站上已登出這台" in output
    assert "無法刪除這台的登入檔" in output
    assert credential_path.exists()
