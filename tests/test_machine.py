"""このマシンの設定ファイル（~/.config/refolio/env。Refolio・Octavo と共有）。例は Refolio の tests/test_config.py と同じ。"""
import os
import sys

from priorwork import api, machine

SAMPLE = """# a comment
AI_URL=http://localhost:11434/v1
AI_MODEL="qwen2.5vl:7b"
AI_ALLOW='gpu-box, 192.168.0.5'
EMPTY=
  SPACED = value with spaces  
UNKNOWN_KEY=whatever
export NOT_A_KEY=1
not a line
HASH=a#b
"""


def test_parse_cases():
    d = machine.parse(SAMPLE)
    assert d["AI_URL"] == "http://localhost:11434/v1"
    assert d["AI_MODEL"] == "qwen2.5vl:7b"                    # 引用符を外す
    assert d["AI_ALLOW"] == "gpu-box, 192.168.0.5"
    assert d["EMPTY"] == ""
    assert d["SPACED"] == "value with spaces"
    assert d["UNKNOWN_KEY"] == "whatever"                     # 残すが、使わない
    assert d["HASH"] == "a#b"                                 # # がコメントになるのは行頭だけ
    assert "NOT_A_KEY" not in d and len(d) == 7


def test_where_the_file_is(monkeypatch, tmp_path):
    monkeypatch.delenv("REFOLIO_CONFIG")
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    assert machine.path() == machine.Path.home() / ".config" / "refolio" / "env"
    if sys.platform.startswith("linux"):
        monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
        assert machine.path() == tmp_path / "refolio" / "env"


def write(tmp_path, text, mode=0o600):
    p = machine.path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    p.chmod(mode)
    return p


def test_environment_then_workspace_then_machine(monkeypatch, tmp_path):
    write(tmp_path, "AI_URL=http://localhost:1/v1\nAI_MODEL=m\nZOTERO_USER_ID=9\nNCBI_API_KEY=file\n"
                    "OPENALEX_MAILTO=file@x\nZOTERO_WRITE=1\nOCTAVO_AI_KEY=secret\n")
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / ".env").write_text("NCBI_API_KEY=workspace\nOPENALEX_MAILTO=\n")
    monkeypatch.setattr(api, "ROOT", ws)
    for k in ("NCBI_API_KEY", "OPENALEX_MAILTO", "ZOTERO_USER_ID", "ZOTERO_WRITE", "OCTAVO_AI_KEY", "AI_URL"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("ZOTERO_USER_ID", "env")
    monkeypatch.setenv("AI_URL", "http://elsewhere/v1")      # 接頭辞の無い AI_URL の環境変数は、ほかのソフトのもの
    monkeypatch.setattr(machine, "SOURCES", {})
    api._load_dotenv()
    env = os.environ
    assert env["ZOTERO_USER_ID"] == "env" and env["NCBI_API_KEY"] == "workspace"
    assert env["OPENALEX_MAILTO"] == "file@x"                 # .env の空の値は、設定していないのと同じ
    assert env["PRIORWORK_AI_URL"] == "http://localhost:1/v1" and env["PRIORWORK_AI_MODEL"] == "m"
    assert "ZOTERO_WRITE" not in env and "OCTAVO_AI_KEY" not in env   # サーベイごとのもの・鍵は読まない
    assert (machine.SOURCES["ZOTERO_USER_ID"], machine.SOURCES["NCBI_API_KEY"],
            machine.SOURCES["PRIORWORK_AI_URL"]) == ("env", "workspace", "machine")
    for k in ("PRIORWORK_AI_URL", "PRIORWORK_AI_MODEL", "OPENALEX_MAILTO", "NCBI_API_KEY"):
        monkeypatch.delenv(k, raising=False)


def test_no_file_is_no_settings():
    assert machine.load() == {}


def test_warns_when_others_can_read(tmp_path, monkeypatch, capsys):
    if os.name != "posix":
        return
    monkeypatch.setattr(machine, "_warned", set())
    write(tmp_path, "AI_MODEL=m\n", 0o644)
    assert machine.load() == {"AI_MODEL": "m"}
    assert "chmod 600" in capsys.readouterr().err
    write(tmp_path, "AI_MODEL=n\n", 0o600)
    monkeypatch.setattr(machine, "_warned", set())
    assert machine.load() == {"AI_MODEL": "n"} and capsys.readouterr().err == ""


def test_write_keeps_lines_and_makes_a_private_file(tmp_path):
    machine.write({"ZOTERO_API_KEY": "k", "AI_URL": "http://localhost:11434/v1"})
    p = machine.path()
    if os.name == "posix":
        assert p.stat().st_mode & 0o777 == 0o600
    p.write_text(p.read_text() + "# note\nZOTERO_API_KEY=old\nZOTERO_API_KEY=k\n")
    machine.write({"ZOTERO_API_KEY": "new", "AI_URL": "", "NAME": " spaced"})
    d = machine.parse(p.read_text())
    assert d == {"ZOTERO_API_KEY": "new", "NAME": " spaced"} and "# note" in p.read_text()
