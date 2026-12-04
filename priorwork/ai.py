"""手元の AI（視覚モデル）のつなぎ先。画像だけの PDF を読むのは Refolio（scan.py）で、ここは設定と確認だけ。

Octavo の `octavo ai` と同じ口: OpenAI 互換の `<url>/chat/completions`（Ollama・LM Studio・llama.cpp の server・vLLM）。

- 設定は、環境変数 ＞ ワークスペースの `.env` ＞ このマシンの `~/.config/refolio/env`（Octavo・Refolio と共有。
  そこでは AI_URL・AI_MODEL・AI_TIMEOUT・AI_ALLOW）。Priorwork の名前は PRIORWORK_AI_URL・PRIORWORK_AI_MODEL・
  PRIORWORK_AI_TIMEOUT（既定 600 秒）・PRIORWORK_AI_ALLOW（localhost のほかに手元とみなすホスト。カンマ区切り）。
- **鍵は読まない。** Priorwork は LLM の API キーを使わない。鍵の要らない、手元のサーバーのためのもの。
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

from . import __version__
from .i18n import t


class AIError(Exception):
    pass


@dataclass
class Endpoint:
    url: str
    model: str
    timeout: int
    allow: str = ""


def endpoint() -> Optional[Endpoint]:
    """設定されたつなぎ先。PRIORWORK_AI_URL が無ければ None（使わない）。モデルが無ければ AIError。"""
    url = (os.environ.get("PRIORWORK_AI_URL") or "").strip()
    if not url:
        return None
    if not url.startswith(("http://", "https://")):
        raise AIError(t("PRIORWORK_AI_URL must be an http:// or https:// address (for example "
                        "http://localhost:11434/v1 for Ollama)"))
    model = (os.environ.get("PRIORWORK_AI_MODEL") or "").strip()
    if not model:
        raise AIError(t("PRIORWORK_AI_URL is set but PRIORWORK_AI_MODEL is not: set the vision model to use "
                        "(for example qwen2.5vl:7b)"))
    try:
        timeout = int(os.environ.get("PRIORWORK_AI_TIMEOUT") or 600)
    except ValueError:
        timeout = 600
    allow = ",".join(h.strip() for h in (os.environ.get("PRIORWORK_AI_ALLOW") or "").split(",") if h.strip())
    return Endpoint(url.rstrip("/"), model, max(timeout, 1), allow)


def _request(ep: Endpoint, method: str, path: str) -> Dict[str, Any]:
    try:
        r = requests.request(method, ep.url + path, timeout=min(ep.timeout, 30),
                             headers={"User-Agent": f"priorwork/{__version__}"})
    except requests.RequestException as e:
        raise AIError(t("could not reach the AI at {url} ({reason}); is the server running?",
                        url=ep.url, reason=e)) from e
    if not r.ok:
        raise AIError(t("the AI at {url} answered {code}: {detail}", url=ep.url, code=r.status_code,
                        detail=(r.text or "")[:300].strip() or r.reason))
    try:
        return r.json()
    except ValueError as e:
        raise AIError(t("the AI at {url} did not answer in JSON", url=ep.url)) from e


def check(ep: Endpoint) -> str:
    """つなぎ先が答えるか（GET <url>/models）。答えなければ AIError。"""
    got = _request(ep, "GET", "/models")
    models = [str(m.get("id")) for m in got.get("data", []) if isinstance(m, dict)]
    if models and ep.model not in models:
        raise AIError(t("the server at {url} does not list the model {model}", url=ep.url, model=ep.model))
    return t("{model} at {url}", model=ep.model, url=ep.url)
