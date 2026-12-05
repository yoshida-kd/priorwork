"""画像だけの PDF: Refolio（refolio text）で文字認識（OCR）し、その本文を Zotero の子の添付 `_ocr.md` に残して次から使う。"""
import os
import shutil
import io
import json
import zipfile

import pytest

from priorwork import cli, fulltext, scaffold, scan, survey, zotero
from priorwork.api import from_openalex
from priorwork.survey import INCLUDED, Survey
from priorwork.zotero import ZoteroClient

from .conftest import openalex_work

SCANNED = "".join(f"\n\n=== page {i} ===\n\nDownloaded from https://example.org" for i in range(1, 9)).strip()
OCR_TEXT = "".join(f"\n\n=== page {i} ===\n\n## Section {i}\n" + "Recognised words of the paper. " * 40
                   for i in range(1, 9)).strip()


class Resp:
    def __init__(self, status=200, body=None, headers=None):
        self.status_code, self.ok, self._body, self.headers = status, status < 400, body, headers or {}
        self.text, self.content = "", body if isinstance(body, bytes) else b""

    def json(self):
        return self._body


class Server:
    """Zotero の Web API・WebDAV・ファイルの置き場（S3）の、添付を足すのに使う部分。"""

    def __init__(self, z, webdav_writable=True):
        self.z, self.calls, self.files, self.version = z, [], {}, 5
        self.items, self.webdav_writable = {}, webdav_writable

    def __call__(self, method, url, params=None, headers=None, auth=None, timeout=None, stream=False, json=None,
                 data=None):
        self.calls.append((method, url, json, data))
        path = url.replace(zotero.API_BASE + "/users/1", "")
        if url.startswith("https://dav.example/"):
            if method == "GET":
                name = url.rsplit("/", 1)[-1]
                return Resp(200, self.files[name]) if name in self.files else Resp(404)
            if not self.webdav_writable:
                return Resp(405)
            self.files[url.rsplit("/", 1)[-1]] = data
            return Resp(201)
        if url == "https://s3.example/up":
            self.files["s3"] = data
            return Resp(201)
        if method == "POST" and path == "/items":
            if json[0].get("key") and "version" not in json[0]:   # 本物の API と同じく、キーを決めた書き込みには版が要る
                return Resp(200, {"successful": {}, "failed": {"0": {
                    "code": 428, "message": "Either If-Unmodified-Since-Version or 'version' property must be "
                                           "provided for 'key'-based writes"}}})
            k = json[0].get("key") or "ATT"
            self.items[k] = {"key": k, "version": self.version, "data": dict(json[0], key=k)}
            return Resp(200, {"successful": {"0": {"key": k, "version": self.version}}, "failed": {}})
        if path.endswith("/children"):
            return Resp(200, list(self.items.values()))
        if path == "/items/ATT/file":
            if "upload" in data:
                return Resp(204)
            return Resp(200, {"url": "https://s3.example/up", "contentType": "multipart/form-data",
                              "prefix": "<p>", "suffix": "</p>", "uploadKey": "UK"})
        k = path.rsplit("/", 1)[-1]
        if path == f"/items/{k}":
            if method == "GET":
                return Resp(200, self.items[k]) if k in self.items else Resp(404)
            self.version += 1
            self.items[k]["data"].update(json)
            self.items[k]["version"] = self.version
            return Resp(204, None, {"Last-Modified-Version": str(self.version)})
        raise AssertionError((method, url))


def client(tmp_path, webdav=True, write=True):
    z = ZoteroClient("key", "1", webdav_url="https://dav.example/zotero" if webdav else "", webdav_user="u",
                     index_path=tmp_path / "zindex.json", write=write)
    base = {"parentItem": "", "contentType": "", "linkMode": "", "filename": "", "year": "1980", "collections": []}
    z._index = {"version": 3, "collections": {}, "items": {
        "P": {**base, "key": "P", "itemType": "journalArticle", "title": "Structure in fives", "doi": "10.1/scan"},
        "PDF": {**base, "key": "PDF", "itemType": "attachment", "parentItem": "P", "contentType": "application/pdf",
                "linkMode": "imported_file", "filename": "Mintzberg-1980.pdf"},
    }}
    z.sync = lambda force=False: z._index
    return z


def test_attaching_the_text_through_webdav(tmp_path, monkeypatch):
    z = client(tmp_path)
    server = Server(z)
    monkeypatch.setattr(zotero.requests, "request", server)
    done = z.attach_text("P", "Mintzberg-1980_ocr.md", OCR_TEXT, note="OCR")
    key = done["key"]
    assert len(key) == 8 and done["version"] == 5
    # ファイルを先に置き、置けてから添付を作る（WebDAV で同期するときの印 md5・mtime も添付に書く）
    assert [m for m, *_ in server.calls[:3]] == ["PUT", "PUT", "POST"]
    made = server.items[key]["data"]
    assert (made["parentItem"], made["linkMode"], made["contentType"]) == ("P", "imported_file", "text/markdown")
    assert made["tags"] == [{"tag": "priorwork:ocr"}] and made["md5"] and made["mtime"]
    with zipfile.ZipFile(io.BytesIO(server.files[f"{key}.zip"])) as zf:
        assert zf.read("Mintzberg-1980_ocr.md").decode() == OCR_TEXT
    assert made["md5"].encode() in server.files[f"{key}.prop"]
    # 足した添付は一覧に入り、次からは文字認識し直さずに読める
    (att,) = z.ocr_attachments("P")
    assert z.download_text(att) == OCR_TEXT


def test_a_read_only_webdav_share_leaves_nothing_in_zotero(tmp_path, monkeypatch):
    z = client(tmp_path)
    server = Server(z, webdav_writable=False)
    monkeypatch.setattr(zotero.requests, "request", server)
    with pytest.raises(zotero.ZoteroError, match=r"WebDAV.*HTTP 405.*作成"):    # サーバーの答えをそのまま示す
        z.attach_text("P", "x_ocr.md", OCR_TEXT)
    assert not server.items and not [c for c in server.calls if "api.zotero.org" in c[1]]


def test_attaching_the_text_through_zotero_storage(tmp_path, monkeypatch):
    z = client(tmp_path, webdav=False)
    server = Server(z)
    monkeypatch.setattr(zotero.requests, "request", server)
    assert z.attach_text("P", "x_ocr.md", OCR_TEXT)["key"] == "ATT"
    assert server.files["s3"] == b"<p>" + OCR_TEXT.encode() + b"</p>"
    assert [d for m, u, j, d in server.calls if u.endswith("/items/ATT/file")][-1] == {"upload": "UK"}


def test_nothing_is_written_without_zotero_write(tmp_path, monkeypatch):
    z = client(tmp_path, write=False)
    server = Server(z)
    monkeypatch.setattr(zotero.requests, "request", server)
    assert fulltext.attach_ocr(OCR_TEXT, {"doi": "10.1/scan", "title": "Structure in fives"}, "a.pdf", "x", z,
                               None) is None
    with pytest.raises(zotero.ZoteroError, match="ZOTERO_WRITE"):
        z.attach_text("P", "x_ocr.md", OCR_TEXT)
    assert not server.calls


# ---- fulltext ----

@pytest.fixture
def ws(tmp_path, monkeypatch, capsys):
    scaffold.init(tmp_path)
    monkeypatch.setattr(survey, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(survey, "STATE_DIR", tmp_path / ".priorwork" / "surveys")
    monkeypatch.setattr(fulltext, "FULLTEXT_DIR", tmp_path / "ft")
    monkeypatch.setattr(fulltext, "find_zotero_pdf", lambda doi: None)
    monkeypatch.setattr(fulltext, "find_zotero_ocr", lambda doi: None)
    monkeypatch.setattr(fulltext, "extract_text", lambda pdf, engine=None: (SCANNED, 8))
    s = Survey.create("t", "scan", {})
    s.upsert(from_openalex(openalex_work(doi="10.1/scan", title="Structure in fives", year=1980)), "search",
             status=INCLUDED)
    s.save()
    s.render()
    pdf = tmp_path / "Mintzberg.1980.pdf"   # 名前のピリオドは _ にする
    pdf.write_bytes(b"%PDF-1.4 scanned")

    def run(*argv, code=0):
        capsys.readouterr()
        try:
            cli.main(list(argv))
        except SystemExit as e:
            assert bool(e.code) == bool(code), e.code
        return capsys.readouterr()
    run.name, run.pdf = s.name, str(pdf)
    return run


ENGINES = {str(i): "ndlocr" for i in range(1, 9)}


def test_without_refolio_a_scanned_pdf_says_how_to_read_it(ws, monkeypatch):
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: None))
    with pytest.raises(SystemExit) as e:
        cli.main(["fulltext", ws.name, "1", "--pdf", ws.pdf])
    assert "priorwork[ocr]" in str(e.value.code) and "refolio setup --ocr" in str(e.value.code)


def test_a_scanned_pdf_is_recognised_and_attached_to_zotero(ws, tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])
    ocr_calls = []
    monkeypatch.setattr(scan, "read", lambda pdf, ep, engine=None: ocr_calls.append((pdf, ep)) or (OCR_TEXT, 8, ENGINES))
    z = client(tmp_path)
    server = Server(z)
    monkeypatch.setattr(zotero.requests, "request", server)
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: z))

    done = ws("fulltext", ws.name, "1", "--pdf", ws.pdf)
    assert "文字認識" in done.out and "Mintzberg_1980_ocr.md" in done.err and "Refolio" in done.err
    assert ocr_calls == [(b"%PDF-1.4 scanned", None)]     # AI を設定していなければ、つなぎ先は渡さない
    info = Survey.load(ws.name).get(1)["fulltext"]
    key = info["zotero_attachment"]
    assert (info["ocr"], info["extractor"], info["pages"]) == ("refolio", "ocr", 8) and key in server.items
    assert "zotero_ocr" not in info
    # Zotero に残す本文には、何で読んだかを書く
    assert "Refolio (NDLOCR-Lite)" in server.items[key]["data"]["note"]
    (w,) = Survey.load(ws.name).zotero_written
    assert (w["action"], w["key"], w["number"]) == ("ocr", key, 1)

    # 次（ほかのマシンでも）は、Zotero に置いた本文を読み、文字認識し直さない
    ws("fulltext", ws.name, "1", "--pdf", ws.pdf, "--refresh")
    assert len(ocr_calls) == 1 and Survey.load(ws.name).get(1)["fulltext"]["ocr"] == "zotero"
    assert len(Survey.load(ws.name).zotero_written) == 1

    # --undo で、足した添付をごみ箱に入れる
    monkeypatch.setattr(z, "check_write_access", lambda: None)
    undone = json.loads(ws("zotero", ws.name, "--undo", "--json").out)
    assert [(x["action"], x["undo"]) for x in undone["written"]] == [("ocr", "trash")]
    assert server.items[key]["data"]["deleted"] == 1 and not Survey.load(ws.name).zotero_written


def test_a_local_ocr_text_is_read_first(ws, tmp_path, monkeypatch):
    local = tmp_path / "Mintzberg-1980_ocr.md"
    local.write_text(OCR_TEXT, encoding="utf-8")
    monkeypatch.setattr(fulltext, "find_zotero_ocr", lambda doi: local)
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])
    monkeypatch.setattr(scan, "read", lambda pdf, ep, engine=None: pytest.fail("OCR again"))
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: None))
    ws("fulltext", ws.name, "1", "--pdf", ws.pdf)
    assert Survey.load(ws.name).get(1)["fulltext"]["ocr"] == "zotero"


def test_when_refolio_fails_the_paper_is_not_read(ws, monkeypatch):
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])

    def fails(pdf, ep, engine=None):
        raise scan.ScanError("Refolio could not read the PDF: no OCR engine")
    monkeypatch.setattr(scan, "read", fails)
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: None))
    with pytest.raises(SystemExit) as e:
        cli.main(["fulltext", ws.name, "1", "--pdf", ws.pdf])
    assert "no OCR engine" in str(e.value.code)


def test_a_failed_attachment_is_kept_in_the_result(ws, tmp_path, monkeypatch):
    """Zotero に足せなかったことは、途中の通知だけでなく結果にも残す（見落とされないように）。"""
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])
    monkeypatch.setattr(scan, "read", lambda pdf, ep, engine=None: (OCR_TEXT, 8, ENGINES))
    z = client(tmp_path)
    monkeypatch.setattr(zotero.requests, "request", Server(z, webdav_writable=False))
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: z))
    out = json.loads(ws("fulltext", ws.name, "1", "--pdf", ws.pdf, "--json").out)
    assert "WebDAV" in out["zotero_attachment_error"] and "zotero_attachment" not in out
    assert not Survey.load(ws.name).zotero_written
    done = ws("fulltext", ws.name, "1", "--pdf", ws.pdf, "--refresh")
    assert "Zotero に足せなかった" in done.out and "WebDAV" in done.out


def test_ocr_can_be_forced_on_a_pdf_with_a_text_layer(ws, tmp_path, monkeypatch):
    """文字の層が化けているときは --ocr で、層を使わずにページの画像を読む（前の認識の結果も使わない）。"""
    garbled = "".join(f"\n\n=== page {i} ===\n\n" + "ãƒ×ﾃ " * 400 for i in range(1, 9))
    monkeypatch.setattr(fulltext, "extract_text", lambda pdf, engine=None: (garbled, 8))
    local = tmp_path / "old_ocr.md"
    local.write_text("old", encoding="utf-8")
    monkeypatch.setattr(fulltext, "find_zotero_ocr", lambda doi: local)
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])
    calls = []
    monkeypatch.setattr(scan, "read", lambda pdf, ep, engine=None: calls.append(engine) or (OCR_TEXT, 8, ENGINES))
    monkeypatch.setattr(cli.ZoteroClient, "from_env", classmethod(lambda cls: None))
    ws("fulltext", ws.name, "1", "--pdf", ws.pdf)
    assert calls == [] and "ocr" not in Survey.load(ws.name).get(1)["fulltext"]     # ふだんは層を使う
    ws("fulltext", ws.name, "1", "--pdf", ws.pdf, "--ocr")
    ws("fulltext", ws.name, "1", "--pdf", ws.pdf, "--ocr", "ai")
    assert calls == ["ndlocr", "ai"] and Survey.load(ws.name).get(1)["fulltext"]["ocr"] == "refolio"


def test_refolio_is_told_the_engine(monkeypatch):
    monkeypatch.setattr(scan, "command", lambda: ["/venv/bin/refolio"])
    monkeypatch.setattr(scan, "too_old", lambda cmd: "")
    fake = Refolio(['{"event":"result","src":"x","pages":1,"engines":{"1":"ndlocr"},"out":null,"text":"PDF"}'])
    monkeypatch.setattr(scan.subprocess, "Popen", fake)
    scan.read(b"%PDF", None, "ndlocr")
    assert fake.calls[0][0][3:] == ["--json", "--engine", "ndlocr"]
    with pytest.raises(scan.ScanError, match="AI_URL"):
        scan.read(b"%PDF", None, "ai")


def test_check_points_to_scans_left_unrecognised(ws, tmp_path):
    from priorwork.check import check_survey
    s = Survey.load(ws.name)
    path = tmp_path / "ft" / "001.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("=== page 1 ===\n\nfrom the SAGE Social Science Collections.\n"
                    + "".join(f"\n\n=== page {i} ===\n\n" for i in range(2, 31)), encoding="utf-8")
    s.get(1)["fulltext"] = {"path": str(path), "source": "zotero:X", "pages": 30, "chars": 40,
                            "page_markers": True, "extractor": "pypdf"}
    s.save()
    found = [m for lvl, m in check_survey(Survey.load(ws.name), None)]
    assert any("--refresh" in m and "#1" in m for m in found), found
    s = Survey.load(ws.name)
    s.get(1)["fulltext"]["ocr"] = "refolio"
    s.save()
    assert not any("--refresh" in m for lvl, m in check_survey(Survey.load(ws.name), None))


# ---- refolio text を呼ぶ ----

class Refolio:
    """`refolio text --json` の代わり。渡された引数と環境を覚え、JSON Lines を返す。"""

    def __init__(self, lines):
        self.lines, self.calls = lines, []

    def __call__(self, argv, stdout=None, env=None, text=None, encoding=None, errors=None):
        self.calls.append((argv, env))
        pdf = open(argv[2], "rb").read()
        outer = self

        class Proc:
            returncode = 1 if any('"error"' in ln for ln in outer.lines) else 0
            stdout = io.StringIO("".join(ln.replace("PDF", pdf.decode()) + "\n" for ln in outer.lines))

            def wait(self):
                return self.returncode
        return Proc()


def test_refolio_gets_the_ai_that_priorwork_uses(monkeypatch, capsys):
    from priorwork import ai
    monkeypatch.setattr(scan, "command", lambda: ["/venv/bin/refolio"])
    monkeypatch.setenv("PRIORWORK_AI_URL", "http://localhost:11434/v1/")
    monkeypatch.setenv("PRIORWORK_AI_MODEL", "qwen2.5vl:7b")
    monkeypatch.setenv("PRIORWORK_AI_ALLOW", " gpu-box , ")
    monkeypatch.setenv("PRIORWORK_AI_TIMEOUT", "120")
    fake = Refolio([
        '{"event":"progress","done":1,"total":2,"stage":"pages"}',
        '{"event":"progress","done":1,"total":1,"stage":"ai"}',
        '{"event":"result","src":"x","pages":2,"engines":{"1":"layer","2":"ai"},"out":null,'
        '"text":"=== page 1 ===\\n\\nPDF"}'])
    monkeypatch.setattr(scan.subprocess, "Popen", fake)
    monkeypatch.setattr(scan, "too_old", lambda cmd: "")
    ep = ai.endpoint()
    text, pages, engines = scan.read(b"%PDF scanned", ep)
    assert (text, pages, engines) == ("=== page 1 ===\n\n%PDF scanned", 2, {"1": "layer", "2": "ai"})
    ((argv, env),) = fake.calls
    assert argv[:2] == ["/venv/bin/refolio", "text"] and argv[3:] == [
        "--json", "--ai-url", "http://localhost:11434/v1", "--ai-model", "qwen2.5vl:7b", "--ai-allow", "gpu-box"]
    assert env["REFOLIO_AI_TIMEOUT"] == "120"
    assert "qwen2.5vl:7b: 1 / 1" in capsys.readouterr().err
    assert scan.tools(engines, ep) == "Refolio (PDF の文字層, AI のモデル qwen2.5vl:7b)"


def test_a_refolio_error_is_reported(monkeypatch):
    monkeypatch.setattr(scan, "command", lambda: ["refolio"])
    monkeypatch.setattr(scan.subprocess, "Popen", Refolio(['{"event":"error","message":"not a local host: x"}']))
    monkeypatch.setattr(scan, "too_old", lambda cmd: "")
    with pytest.raises(scan.ScanError, match="not a local host"):
        scan.read(b"%PDF", None)


# ---- 手元の AI のつなぎ先（PRIORWORK_AI_URL） ----

class AIServer:
    """OpenAI 互換の口（Ollama など）の /models。"""

    def __init__(self, models=("qwen2.5vl:7b",)):
        self.calls, self.models = [], models

    def __call__(self, method, url, timeout=None, headers=None):
        self.calls.append((method, url, headers))
        assert url == "http://localhost:11434/v1/models"
        return Resp(200, {"data": [{"id": m} for m in self.models]})


def test_the_ai_settings(monkeypatch):
    from priorwork import ai
    monkeypatch.setenv("PRIORWORK_AI_URL", "http://localhost:11434/v1/")
    monkeypatch.setenv("PRIORWORK_AI_MODEL", "qwen2.5vl:7b")
    server = AIServer()
    monkeypatch.setattr(ai.requests, "request", server)
    ep = ai.endpoint()
    assert (ep.url, ep.model, ep.timeout, ep.allow) == ("http://localhost:11434/v1", "qwen2.5vl:7b", 600, "")
    assert "qwen2.5vl:7b" in ai.check(ep)
    assert all("Authorization" not in h for *_, h in server.calls)   # 鍵は送らない
    server.models = ("llava:7b",)
    with pytest.raises(ai.AIError, match="qwen2.5vl"):
        ai.check(ep)
    monkeypatch.delenv("PRIORWORK_AI_MODEL")
    with pytest.raises(ai.AIError, match="PRIORWORK_AI_MODEL"):
        ai.endpoint()
    monkeypatch.delenv("PRIORWORK_AI_URL")
    assert ai.endpoint() is None


@pytest.mark.skipif(os.name != "posix", reason="a shell script stands in for refolio")
def test_an_old_refolio_is_reported_not_run(tmp_path, monkeypatch):
    """PATH の refolio が古い（`refolio text` が無い）と、doctor が WARN を出し、読むときも案内して止まる。"""
    from priorwork import doctor
    old = tmp_path / "refolio"
    old.write_text("#!/bin/sh\necho 'refolio 0.1.2b1'\n")
    old.chmod(0o755)
    monkeypatch.setattr(scan, "command", lambda: [str(old)])
    assert "0.1.2b1" in scan.too_old([str(old)]) and "0.1.6" in scan.too_old([str(old)])
    with pytest.raises(scan.ScanError, match="0.1.2b1"):
        scan.read(b"%PDF", None)
    scaffold.init(tmp_path / "ws")
    found = [c for c in doctor.run_checks(tmp_path / "ws") if c[1] == "スキャンした PDF"]
    assert found and found[0][0] == doctor.WARN and "0.1.2b1" in found[0][2], found
    new = tmp_path / "new" / "refolio"
    new.parent.mkdir()
    new.write_text("#!/bin/sh\necho 'refolio 0.1.6'\n")
    new.chmod(0o755)
    assert scan.too_old([str(new)]) == ""
    ext = tmp_path / "globalStorage" / "yoshida-kd.refolio" / "env" / "bin" / "refolio"
    ext.parent.mkdir(parents=True)
    shutil.copy(old, ext)
    assert "Refolio: セットアップ" in scan.too_old([str(ext)]) and "Refolio: セットアップ" not in scan.too_old([str(old)])
