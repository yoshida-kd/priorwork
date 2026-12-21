"""設定（`priorwork settings`）: API キーなどと、SSCI 収録リストの取り込み。

API キー・Zotero・手元の AI は、このマシンの設定ファイル `~/.config/refolio/env`（Octavo・Refolio と共有。
machine.py）に置く。ワークスペースの `.env` は、そのワークスペースだけで変えたいもの（と ZOTERO_WRITE）の置き場で、
そこに値があればマシンの設定より勝つ。書き換えは、いま効いている側に書く（`.env` に値があれば `.env`、
無ければマシンの設定）。`--move-to-machine` で `.env` の値をマシンの設定に移せる。

VS Code の拡張機能の設定ページがこれを通して読み書きする（拡張機能はファイルを直接触らない）。
キーの値は表示しない（「設定済みか」だけを返す）。書き換えはキーを引数に載せないよう、標準入力の JSON で受け取る。
コメントや、ここで扱わない行はそのまま残す。
"""

import os
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import machine, ssci
from .i18n import t
from .workspace import ASSETS_DIR, data_dir

# (変数名, 秘密か)。並びは設定ページの並び
ITEMS = [
    ("SEMANTIC_SCHOLAR_API_KEY", True),
    ("OPENALEX_API_KEY", True),
    ("OPENALEX_MAILTO", False),
    ("NCBI_API_KEY", True),
    ("ZOTERO_API_KEY", True),
    ("ZOTERO_USER_ID", False),
    ("ZOTERO_WRITE", False),
    ("ZOTERO_DATA_DIR", False),
    ("ZOTERO_WEBDAV_URL", False),
    ("ZOTERO_WEBDAV_USER", False),
    ("ZOTERO_WEBDAV_PASSWORD", True),
    ("PRIORWORK_AI_URL", False),
    ("PRIORWORK_AI_MODEL", False),
    ("PRIORWORK_CARD_WORKERS", False),
    ("PRIORWORK_CARD_MODEL", False),
]
# 選んで決める設定（設定のページでは選択肢で見せる）。空は既定（1 本ずつ・同じモデル）
CHOICES = {"PRIORWORK_CARD_WORKERS": ["1", "2", "3", "4"], "PRIORWORK_CARD_MODEL": ["same", "sonnet"]}
SECRETS = {k for k, secret in ITEMS if secret}
# マシンの設定に置くもの（ZOTERO_WRITE はサーベイごとに決めるので、ワークスペースの .env だけ）
MACHINE = {k for k, _ in ITEMS if machine.file_key(k) in machine.KEYS}
SSCI_FILE = "ssci_journals.csv"   # 取り込んだリストの置き場所（ssci.DEFAULT_SSCI_LIST と同じ名前）
SCIE_FILE = "scie_journals.csv"   # 同じく ssci.DEFAULT_SCIE_LIST

_LINE = re.compile(r"^\s*(#\s*)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$")


class SettingsError(Exception):
    pass


def env_path(root: Path) -> Path:
    return root / ".env"


def _unquote(raw: str) -> str:
    v = raw.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return re.split(r"\s+#", v, 1)[0].strip()   # 引用符の無い値の後ろのコメント


def _quote(value: str) -> str:
    if not re.search(r"[\s#'\"]", value):
        return value
    if "'" not in value:
        return f"'{value}'"   # 一重引用符の中は、python-dotenv もそのまま読む（\ を解釈しない）
    raise SettingsError(t("A value cannot contain both a quote (') and spaces or #: {value}", value=value))


def read_env(root: Path) -> Dict[str, str]:
    """`.env` の値（コメントアウトされた行は読まない）。"""
    try:
        lines = env_path(root).read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}
    values = {}
    for line in lines:
        m = _LINE.match(line)
        if m and not m.group(1):
            values[m.group(2)] = _unquote(m.group(3))
    return values


def status(root: Path) -> Dict[str, Any]:
    env, shared = read_env(root), machine.load(warn=False)
    items = []
    for k, secret in ITEMS:
        ws = env.get(k, "")
        mv = shared.get(machine.file_key(k), "") if k in MACHINE else ""
        value, source = (ws, "workspace") if ws else ((mv, "machine") if mv else ("", ""))
        items.append({"key": k, "secret": secret, "set": bool(value), "value": "" if secret else value,
                      "source": source, "choices": CHOICES.get(k)})
    lst = ssci.get_ssci_list()
    scie = ssci.get_scie_list()
    return {"env": str(env_path(root)), "exists": env_path(root).is_file(), "items": items,
            "machine": str(machine.path()), "machine_exists": machine.path().is_file(),
            "ssci": {"file": lst.path.name if lst.loaded and lst.path else None, "journals": len(lst.titles)},
            "scie": {"file": scie.path.name if scie.loaded and scie.path else None, "journals": len(scie.titles)}}


def update(root: Path, values: Dict[str, Optional[str]]) -> List[str]:
    """値を書き換える。None はそのまま、空文字は消す。変えた変数名を返す。
    ワークスペースの .env に値があるもの（と ZOTERO_WRITE）は .env に、ほかはマシンの設定に書く。消すときは両方から。"""
    known = {k for k, _ in ITEMS}
    unknown = sorted(set(values) - known)
    if unknown:
        raise SettingsError(t("Unknown settings: {names}", names=", ".join(unknown)))
    env, shared = read_env(root), machine.load(warn=False)
    to_ws: Dict[str, str] = {}
    to_machine: Dict[str, str] = {}
    changed = []
    for key, value in values.items():
        if value is None:
            continue
        value = value.strip()
        if "\n" in value or "\r" in value:
            raise SettingsError(t("A value must be on one line: {key}", key=key))
        if value and key in CHOICES and value not in CHOICES[key]:
            raise SettingsError(t("{key} is one of: {choices}", key=key, choices=", ".join(CHOICES[key])))
        fk = machine.file_key(key)
        if key not in MACHINE or env.get(key):
            if env.get(key, "") != value:
                to_ws[key] = value
            if not value and shared.get(fk):
                to_machine[fk] = ""
        elif shared.get(fk, "") != value:
            to_machine[fk] = value
        else:
            continue
        if key in to_ws or fk in to_machine:
            changed.append(key)
    if to_ws:
        _write_workspace(root, to_ws)
    if to_machine:
        try:
            machine.write(to_machine)
        except ValueError as e:
            raise SettingsError(t("A value must be on one line: {key}", key=e)) from e
    return changed


def move_to_machine(root: Path) -> Dict[str, List[str]]:
    """ワークスペースの .env の値（ZOTERO_WRITE を除く）を、マシンの設定に移す。マシンの設定に別の値があるものは
    移さない（conflicts）。{"moved": [...], "conflicts": [...]}。"""
    env, shared = read_env(root), machine.load(warn=False)
    moved, conflicts, to_machine = [], [], {}
    for key, _ in ITEMS:
        value, fk = env.get(key, ""), machine.file_key(key)
        if key not in MACHINE or not value:
            continue
        if shared.get(fk) and shared[fk] != value:
            conflicts.append(key)
            continue
        to_machine[fk] = value
        moved.append(key)
    if moved:
        machine.write(to_machine)
        _write_workspace(root, {k: "" for k in moved})
    return {"moved": moved, "conflicts": conflicts}


def _write_workspace(root: Path, values: Dict[str, str]) -> None:
    """ワークスペースの .env の該当の行だけを書き換える（無ければ env.example から作る）。"""
    path = env_path(root)
    if not path.exists():
        example = ASSETS_DIR / "env.example"
        path.write_text(example.read_text(encoding="utf-8") if example.exists() else "", encoding="utf-8")
    lines = path.read_text(encoding="utf-8").splitlines()
    for key, value in values.items():
        new = f"{key}={_quote(value)}"
        matches = [(i, m) for i, m in ((i, _LINE.match(ln)) for i, ln in enumerate(lines)) if m and m.group(2) == key]
        active = [i for i, m in matches if not m.group(1)]
        commented = [i for i, m in matches if m.group(1)]
        if active:
            lines[active[0]] = new
            for i in reversed(active[1:]):   # 同じ変数が何度も書かれていたら、最初の1つにまとめる
                del lines[i]
        elif commented:
            lines[commented[0]] = new
        else:
            lines.append(new)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if os.name == "posix":
        path.chmod(0o600)


def import_ssci(root: Path, src: Path) -> Dict[str, Any]:
    """Master Journal List からダウンロードした SSCI の CSV を、ワークスペースに取り込む。"""
    return _import_list(root, src, SSCI_FILE)


def import_scie(root: Path, src: Path) -> Dict[str, Any]:
    """Master Journal List からダウンロードした SCIE の CSV を、ワークスペースに取り込む。"""
    return _import_list(root, src, SCIE_FILE)


def _import_list(root: Path, src: Path, name: str) -> Dict[str, Any]:
    src = src.expanduser()
    if not src.is_file():
        raise SettingsError(t("File not found: {path}", path=src))
    try:
        lst = ssci.SSCIJournalList(src)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise SettingsError(t("Could not read {file}: {error}", file=src.name, error=e)) from e
    if not lst.loaded:
        raise SettingsError(t("{file} has no journal title or ISSN column. Download the list as CSV from "
                              "the Master Journal List", file=src.name))
    dest = data_dir(root) / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != dest.resolve():
        shutil.copyfile(src, dest)
    ssci._list_cache = ssci._scie_cache = None   # このプロセスでも新しいリストを使う
    return {"file": dest.name, "journals": len(lst.titles)}


def card_settings() -> Dict[str, Any]:
    """カードの記入の進め方（PRIORWORK_CARD_WORKERS・PRIORWORK_CARD_MODEL。ワークスペースの .env）。
    workers が 2 以上なら、エージェントはサブエージェントに並列で書かせる（スキル priorwork-extract）。"""
    raw = os.environ.get("PRIORWORK_CARD_WORKERS", "").strip()
    workers = int(raw) if raw in CHOICES["PRIORWORK_CARD_WORKERS"] else 1
    model = os.environ.get("PRIORWORK_CARD_MODEL", "").strip().lower()
    return {"workers": workers, "model": model if model in CHOICES["PRIORWORK_CARD_MODEL"] else "same",
            "batch": CARD_BATCH}


CARD_BATCH = 5   # 並列のとき、サブエージェント一つに渡す論文の数（上限で止まっても失うのはこの分だけ）
