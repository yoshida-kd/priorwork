"""並列でカードを書くための土台: 本文の一括取得（fulltext --all）・サーベイの鍵・設定（PRIORWORK_CARD_*）。"""

import json
import multiprocessing
import os

import pytest

from priorwork import cli, settings
from priorwork.fulltext import FulltextError
from priorwork.survey import INCLUDED, Survey, survey_lock


@pytest.fixture
def three_included(s2_record):
    s = Survey.create("t", "par", {})
    for i in range(3):
        s.upsert(s2_record(title=f"Paper {i}", doi=f"10.1/p{i}"), "search", status=INCLUDED)
    s.save()
    s.render()
    return s


def test_fulltext_all_fetches_the_missing_ones_and_keeps_going(three_included, monkeypatch, capsys):
    s = three_included
    calls = []

    def fake(entry, client, pdf_path=None, zotero=None, ocr=None):
        calls.append(entry["number"])
        if entry["number"] == 2:
            raise FulltextError("No full-text PDF was found:\n  - nothing")
        return {"path": f"{entry['number']}.txt", "source": "oa:x", "pages": 3, "chars": 900, "page_markers": True}
    monkeypatch.setattr(cli, "fetch_fulltext", fake)

    with pytest.raises(SystemExit):
        cli.main(["fulltext", "par"])            # 番号も --all も無い
    capsys.readouterr()
    cli.main(["fulltext", "par", "--all", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert [f["number"] for f in out["fetched"]] == [1, 3] and [f["number"] for f in out["failed"]] == [2]
    s = Survey.load("par")
    assert s.get(1)["fulltext"]["source"] == "oa:x" and "fulltext_failed" in s.get(2)

    calls.clear()   # 二度目は、取れなかったものだけを取り直す（PDF が後から Zotero に入ることがある）
    cli.main(["fulltext", "par", "--all"])
    assert calls == [2] and "1 本は見つからず、2 本は取得済み" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="--all"):
        cli.main(["fulltext", "par", "--all", "--ocr"])


def _hold(path, name, ready, release):   # 別のプロセスで鍵を持ち続ける
    from pathlib import Path
    with survey_lock(name, Path(path)):
        ready.set()
        release.wait(10)


def test_the_survey_lock_makes_writers_wait(tmp_path):
    ctx = multiprocessing.get_context("fork")
    ready, release = ctx.Event(), ctx.Event()
    p = ctx.Process(target=_hold, args=(str(tmp_path / "state"), "par", ready, release))
    p.start()
    try:
        assert ready.wait(10)
        import fcntl
        lock = tmp_path / "cache" / "locks" / "par.lock"
        with open(lock, "a") as f:
            with pytest.raises(BlockingIOError):   # 持たれている間は取れない
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        release.set()
        p.join(10)
        with survey_lock("par", tmp_path / "state"):   # 放されたら取れる
            pass
    finally:
        release.set()
        p.join(10)


def test_card_settings_and_the_next_step(three_included, monkeypatch, capsys):
    assert settings.card_settings() == {"workers": 1, "model": "same", "batch": 5}
    step = {st["id"]: st for st in json.loads(_status(capsys))["next"]}["fill"]
    assert step["args"] == ["fulltext", three_included.name, "1"] and "並列" not in step["text"]

    monkeypatch.setenv("PRIORWORK_CARD_WORKERS", "3")
    monkeypatch.setenv("PRIORWORK_CARD_MODEL", "sonnet")
    detail = json.loads(_status(capsys))
    assert detail["cards"] == {"workers": 3, "model": "sonnet", "batch": 5}
    step = {st["id"]: st for st in detail["next"]}["fill"]
    assert step["args"] == ["fulltext", three_included.name, "--all"] and "3 個までのサブエージェントに 5 本ずつ" in step["text"]

    monkeypatch.setenv("PRIORWORK_CARD_WORKERS", "9")   # 選択肢に無い値は既定に
    assert settings.card_settings()["workers"] == 1


def test_card_settings_are_checked_and_kept_in_the_workspace(tmp_path, monkeypatch):
    with pytest.raises(settings.SettingsError, match="1, 2, 3, 4"):
        settings.update(tmp_path, {"PRIORWORK_CARD_WORKERS": "8"})
    assert settings.update(tmp_path, {"PRIORWORK_CARD_WORKERS": "2", "PRIORWORK_CARD_MODEL": "sonnet"})
    env = (tmp_path / ".env").read_text(encoding="utf-8")
    assert "PRIORWORK_CARD_WORKERS=2" in env and "PRIORWORK_CARD_MODEL=sonnet" in env
    items = {i["key"]: i for i in settings.status(tmp_path)["items"]}
    assert items["PRIORWORK_CARD_MODEL"]["choices"] == ["same", "sonnet"] and items["PRIORWORK_CARD_WORKERS"]["source"] == "workspace"
    assert not os.environ.get("PRIORWORK_CARD_WORKERS")


def _status(capsys):
    capsys.readouterr()
    cli.main(["status", "par", "--json"])
    return capsys.readouterr().out
