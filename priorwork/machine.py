"""このマシンの設定ファイル（Refolio・Priorwork・Octavo で共有する。1 台に 1 つ）。

場所: $REFOLIO_CONFIG、無ければ Linux で XDG_CONFIG_HOME があれば ${XDG_CONFIG_HOME}/refolio/env、
それも無ければどの OS でも ~/.config/refolio/env（Windows も %USERPROFILE%\\.config\\refolio\\env）。

形式（.env）: 1 行に KEY=value。行頭の `#` はコメント（行の途中の `#` は値の一部）。値は "..." / '...' で
囲んでよい。export や ${...} の展開はしない。知らないキーは無視する。読み方は Refolio の refolio/config.py と同じ
（tests/test_machine.py が同じ例で確かめる）。

どれが勝つか: プロセスの環境変数 ＞ ワークスペースの .env ＞ このファイル。Priorwork の名前が違うキー
（AI_URL → PRIORWORK_AI_URL など）は、Priorwork の名前の環境変数だけを見る。接頭辞の無い AI_URL の環境変数は
読まない（ほかのソフトのものかもしれない）。AI の鍵は、どこからも読まない。
"""
from __future__ import annotations

import os
import re
import stat
import sys
from pathlib import Path
from typing import Dict, Optional

from .i18n import t

_LINE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$")

# ファイルのキー → Priorwork の変数名（ファイルで共有する名前と Priorwork の名前が違うもの）
RENAMED = {"AI_URL": "PRIORWORK_AI_URL", "AI_MODEL": "PRIORWORK_AI_MODEL", "AI_TIMEOUT": "PRIORWORK_AI_TIMEOUT",
           "AI_ALLOW": "PRIORWORK_AI_ALLOW"}
# Priorwork がファイルから読むキー（ファイルでの名前）。ZOTERO_WRITE はサーベイごとに決めるので、ここには無い
KEYS = ("SEMANTIC_SCHOLAR_API_KEY", "OPENALEX_API_KEY", "OPENALEX_MAILTO", "NCBI_API_KEY",
        "ZOTERO_API_KEY", "ZOTERO_USER_ID", "ZOTERO_DATA_DIR",
        "ZOTERO_WEBDAV_URL", "ZOTERO_WEBDAV_USER", "ZOTERO_WEBDAV_PASSWORD",
        "SSCI_JOURNAL_LIST", "SCIE_JOURNAL_LIST", *RENAMED)
_warned = set()
# 変数名 → 値の出どころ（"env" / "workspace" / "machine"）。api が起動時に埋める（doctor が示す）
SOURCES: Dict[str, str] = {}


def path() -> Path:
    v = os.environ.get("REFOLIO_CONFIG")
    if v:
        return Path(v)
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg and sys.platform.startswith("linux"):
        return Path(xdg) / "refolio" / "env"
    return Path.home() / ".config" / "refolio" / "env"


def file_key(name: str) -> str:
    """Priorwork の変数名 → ファイルでの名前（PRIORWORK_AI_URL → AI_URL）。"""
    for k, v in RENAMED.items():
        if v == name:
            return k
    return name


def own_name(key: str) -> str:
    """ファイルでの名前 → Priorwork の変数名（AI_URL → PRIORWORK_AI_URL）。"""
    return RENAMED.get(key, key)


def parse(text: str) -> Dict[str, str]:
    """ファイルの中身 → {キー: 値}。同じキーは後の行が勝つ。"""
    out = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = _LINE.match(line)
        if not m:
            continue
        k, v = m.groups()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        out[k] = v
    return out


def loose(p: Path) -> bool:
    """POSIX で、持ち主のほかにも読める（600 より緩い）か。"""
    if os.name != "posix":
        return False
    try:
        return bool(p.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO))
    except OSError:
        return False


def load(p: Optional[Path] = None, warn: bool = True) -> Dict[str, str]:
    """ファイルの {キー: 値}（無ければ空）。ほかの人も読める権限なら、一度だけ警告する。"""
    p = p or path()
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError:
        return {}
    if warn and loose(p) and str(p) not in _warned:
        _warned.add(str(p))
        print("[Notice] " + t("{path} can be read by other users; it holds keys, so make it mode 600 "
                              "(chmod 600 {path})", path=p), file=sys.stderr)
    return parse(text)


def fill_environ(before: set) -> Dict[str, str]:
    """ファイルの値を、まだ値の無い Priorwork の変数に入れる。入れた {Priorwork の変数名: "machine"} を返す。
    before は、ワークスペースの .env を読む前から環境変数にあった名前（doctor が出どころを示すのに使う）。"""
    filled = {}
    values = load()
    for key in KEYS:
        name, value = own_name(key), values.get(key, "")
        if value and not os.environ.get(name):
            os.environ[name] = value
            filled[name] = "machine"
    return filled


def write(values: Dict[str, str], p: Optional[Path] = None) -> None:
    """ファイルの該当の行だけを書き換える（空の値はその行を消す）。ほかの行とコメントは残す。新しく作るときは 600。
    values のキーはファイルでの名前。"""
    p = p or path()
    try:
        lines = p.read_text(encoding="utf-8-sig").splitlines()
        new_file = False
    except FileNotFoundError:
        lines, new_file = [t("# Settings shared by Refolio, Priorwork and Octavo on this machine (KEY=value)")], True
    for key, value in values.items():
        if "\n" in value or "\r" in value:
            raise ValueError(key)
        quoted = value if not re.search(r"^\s|\s$|^[\"']", value) else (f"'{value}'" if "'" not in value
                                                                         else f'"{value}"')
        at = [i for i, ln in enumerate(lines)
              if not ln.lstrip().startswith("#") and (m := _LINE.match(ln)) and m.group(1) == key]
        if value:
            if at:
                lines[at[-1]] = f"{key}={quoted}"   # 後の行が勝つので、最後の行を書き換える
                for i in reversed(at[:-1]):
                    del lines[i]
            else:
                lines.append(f"{key}={quoted}")
        else:
            for i in reversed(at):
                del lines[i]
    p.parent.mkdir(parents=True, exist_ok=True)
    if new_file and os.name == "posix":
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    else:
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
