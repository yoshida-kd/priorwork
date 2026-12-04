"""画像だけの PDF の文字を、Refolio（`refolio text`）で読む。

Refolio はファミリーの PDF の道具で、ページごとに 文字層 → NDLOCR-Lite（手元の文字認識。`refolio setup --ocr`）
→ 手元の AI（視覚モデル）の順で読む。Priorwork はおまけの依存として入れる（`pip install "priorwork[ocr]"`）。

手元の AI のつなぎ先は Priorwork が決めて（環境変数 ＞ ワークスペースの .env ＞ ~/.config/refolio/env）、
`--ai-url` / `--ai-model` / `--ai-allow` で渡す。送り先が手元のホスト（localhost と AI_ALLOW）でなければ、
Refolio が送らずに止める。鍵は送らない。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .ai import Endpoint
from .i18n import t

INSTALL = 'pip install "priorwork[ocr]"'


class ScanError(Exception):
    pass


def command() -> Optional[List[str]]:
    """refolio のコマンド。Priorwork と同じ環境（venv）にあればそれを、無ければ PATH のもの。"""
    here = Path(sys.executable).parent
    for name in ("refolio", "refolio.exe"):
        if (here / name).is_file():
            return [str(here / name)]
    found = shutil.which("refolio")
    return [found] if found else None


def read(pdf: bytes, ep: Optional[Endpoint]) -> Tuple[str, int, Dict[str, str]]:
    """PDF の文字を読む。(ページの印 `=== page N ===` 付きの Markdown, ページ数, {ページ: 使った道具})。"""
    cmd = command()
    if not cmd:
        raise ScanError(t("Refolio is not installed: {install}", install=INSTALL))
    env = dict(os.environ)
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "paper.pdf"
        src.write_bytes(pdf)
        argv = [*cmd, "text", str(src), "--json"]
        if ep is not None:
            argv += ["--ai-url", ep.url, "--ai-model", ep.model]
            if ep.allow:
                argv += ["--ai-allow", ep.allow]
            env["REFOLIO_AI_TIMEOUT"] = str(ep.timeout)
        result, error = None, ""   # Refolio の stderr（警告など）は、そのまま利用者に見せる
        try:
            proc = subprocess.Popen(argv, stdout=subprocess.PIPE, env=env, text=True,
                                    encoding="utf-8", errors="replace")
        except OSError as e:
            raise ScanError(t("could not run Refolio ({reason})", reason=e)) from e
        for line in proc.stdout:
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            kind = msg.get("event")
            if kind == "progress":
                stage = {"ndlocr": "NDLOCR-Lite", "ai": t("the AI model {model}", model=ep.model if ep else "?")
                         }.get(msg.get("stage"), "")
                if stage:
                    print("  " + t("{stage}: {done} of {total}", stage=stage, done=msg.get("done"),
                                   total=msg.get("total")), file=sys.stderr, flush=True)
            elif kind == "result":
                result = msg
            elif kind == "error":
                error = str(msg.get("message") or "")
        proc.wait()
    if result is None or proc.returncode:
        detail = error or t("exit code {code}", code=proc.returncode)
        raise ScanError(t("Refolio could not read the PDF: {error}", error=detail))
    return str(result.get("text") or ""), int(result.get("pages") or 0), dict(result.get("engines") or {})


def tools(engines: Dict[str, str], ep: Optional[Endpoint]) -> str:
    """使った道具の名前（Zotero に残す本文の注に書く）。"""
    names = {"layer": t("the PDF's text layer"), "ndlocr": "NDLOCR-Lite",
             "ai": t("the AI model {model}", model=ep.model if ep else "?")}
    used = []
    for e in engines.values():
        if names.get(e, e) not in used:
            used.append(names.get(e, e))
    return "Refolio (" + ", ".join(used) + ")" if used else "Refolio"
