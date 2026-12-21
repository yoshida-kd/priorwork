"""設定（`priorwork settings`）。マシンの設定と .env の書き換え、SSCI リストの取り込み。"""

import os
from pathlib import Path

import pytest

from priorwork import machine, settings, ssci


def machine_file(tmp_path):
    """conftest が REFOLIO_CONFIG で指す、テストごとのマシンの設定ファイル。"""
    return Path(os.environ["REFOLIO_CONFIG"])


def test_update_writes_where_the_value_is_in_effect(tmp_path):
    (tmp_path / ".env").write_text("# my notes\nSEMANTIC_SCHOLAR_API_KEY=old\nOTHER=1\n# ZOTERO_DATA_DIR=\n")
    changed = settings.update(tmp_path, {"SEMANTIC_SCHOLAR_API_KEY": "new key", "ZOTERO_DATA_DIR": r"C:\Zotero",
                                         "ZOTERO_API_KEY": None, "OPENALEX_MAILTO": "me@example.com",
                                         "ZOTERO_WRITE": "1"})
    assert changed == ["SEMANTIC_SCHOLAR_API_KEY", "ZOTERO_DATA_DIR", "OPENALEX_MAILTO", "ZOTERO_WRITE"]
    # .env に値があったもの（と、サーベイごとに決める ZOTERO_WRITE）は .env に。コメントと他の行は残す
    assert (tmp_path / ".env").read_text() == ("# my notes\nSEMANTIC_SCHOLAR_API_KEY='new key'\nOTHER=1\n"
                                               "# ZOTERO_DATA_DIR=\nZOTERO_WRITE=1\n")
    # ほかはこのマシンの設定に（本人だけが読める）
    shared = machine_file(tmp_path)
    assert machine.parse(shared.read_text()) == {"ZOTERO_DATA_DIR": r"C:\Zotero", "OPENALEX_MAILTO": "me@example.com"}
    if os.name == "posix":
        assert shared.stat().st_mode & 0o777 == 0o600
    items = {i["key"]: i for i in settings.status(tmp_path)["items"]}
    assert items["SEMANTIC_SCHOLAR_API_KEY"] == {"key": "SEMANTIC_SCHOLAR_API_KEY", "secret": True, "set": True,
                                                 "value": "", "source": "workspace", "choices": None}
    assert items["OPENALEX_MAILTO"]["value"] == "me@example.com" and items["OPENALEX_MAILTO"]["source"] == "machine"
    assert not items["ZOTERO_API_KEY"]["set"] and items["ZOTERO_API_KEY"]["source"] == ""

    settings.update(tmp_path, {"SEMANTIC_SCHOLAR_API_KEY": ""})        # 空文字で消す
    assert "SEMANTIC_SCHOLAR_API_KEY=\n" in (tmp_path / ".env").read_text()
    assert settings.update(tmp_path, {"OPENALEX_MAILTO": "me@example.com"}) == []
    assert settings.update(tmp_path, {"OPENALEX_MAILTO": ""}) == ["OPENALEX_MAILTO"]
    assert "OPENALEX_MAILTO" not in shared.read_text()


def test_the_machine_file_keeps_other_lines_and_uses_the_shared_names(tmp_path):
    shared = machine_file(tmp_path)
    shared.parent.mkdir(parents=True)
    shared.write_text("# mine\nREFOLIO_HOME=/opt/refolio\nAI_URL=http://old/v1\n")
    settings.update(tmp_path, {"PRIORWORK_AI_URL": "http://localhost:11434/v1", "PRIORWORK_AI_MODEL": "gemma4:26b"})
    assert shared.read_text() == ("# mine\nREFOLIO_HOME=/opt/refolio\nAI_URL=http://localhost:11434/v1\n"
                                  "AI_MODEL=gemma4:26b\n")
    assert not (tmp_path / ".env").exists()


def test_move_to_machine(tmp_path):
    (tmp_path / ".env").write_text("NCBI_API_KEY=n1\nZOTERO_USER_ID=7\nZOTERO_WRITE=1\nOPENALEX_MAILTO=a@b\n")
    shared = machine_file(tmp_path)
    shared.parent.mkdir(parents=True)
    shared.write_text("OPENALEX_MAILTO=other@b\n")
    got = settings.move_to_machine(tmp_path)
    # マシンに別の値があるものは移さない。ZOTERO_WRITE はワークスペースのもの
    assert got == {"moved": ["NCBI_API_KEY", "ZOTERO_USER_ID"], "conflicts": ["OPENALEX_MAILTO"]}
    assert machine.parse(shared.read_text()) == {"OPENALEX_MAILTO": "other@b", "NCBI_API_KEY": "n1",
                                                 "ZOTERO_USER_ID": "7"}
    assert settings.read_env(tmp_path) == {"NCBI_API_KEY": "", "ZOTERO_USER_ID": "", "ZOTERO_WRITE": "1",
                                           "OPENALEX_MAILTO": "a@b"}


def test_update_rejects_bad_input(tmp_path):
    with pytest.raises(settings.SettingsError):
        settings.update(tmp_path, {"PATH": "x"})
    with pytest.raises(settings.SettingsError):
        settings.update(tmp_path, {"ZOTERO_USER_ID": "1\n2"})
    settings.update(tmp_path, {"ZOTERO_WRITE": "1"})       # .env を作るときは env.example から
    text = (tmp_path / ".env").read_text()
    assert "ZOTERO_WRITE=1\n" in text and "SEMANTIC_SCHOLAR_API_KEY=" in text


def test_import_ssci(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", lambda root: root / ".priorwork" / "data")
    good = tmp_path / "Social Sciences Citation Index (SSCI).csv"
    good.write_text("Journal title,ISSN,eISSN\nJOURNAL OF POLITICS,0022-3816,1468-2508\n")
    got = settings.import_ssci(tmp_path, good)
    assert got == {"file": "ssci_journals.csv", "journals": 1}
    assert (tmp_path / ".priorwork" / "data" / "ssci_journals.csv").read_text() == good.read_text()
    assert ssci._list_cache is None
    bad = tmp_path / "other.csv"
    bad.write_text("name,value\na,1\n")
    with pytest.raises(settings.SettingsError):
        settings.import_ssci(tmp_path, bad)
