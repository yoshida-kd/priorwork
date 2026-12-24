"""ワークスペースの診断（`priorwork doctor`）。新しいワークスペースを作った直後や、動作がおかしいときに使う。

VS Code の拡張機能も `priorwork doctor --json` でこの結果を読む（項目のキーは CHECK_KEYS）。
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, List, Optional, Tuple

from . import __version__, disciplines, i18n, octavo, scaffold, ssci
from .i18n import t
from .workspace import meta_dir, reports_dir, state_dir, workspace_lang
from .zotero import ZoteroClient, ZoteroError

OK, WARN, NG = "ok", "warn", "ng"
Check = Tuple[str, str, str]  # (レベル, 項目, 説明)


def _pinned_version(root: Path) -> Optional[str]:
    try:
        text = (root / "requirements.txt").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(rf"^\s*{scaffold.DIST}\s*==\s*v?(\d+(?:\.\d+)*)\s*$", text, re.MULTILINE)
    return m.group(1) if m else None


def _git(root: Path, *args: str) -> Optional[subprocess.CompletedProcess]:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    except OSError:
        return None


def git_checks(root: Path) -> List[Check]:
    """ワークスペースは GitHub で管理する前提。リポジトリ・リモート・.env の扱いを確認する。"""
    name = "Git"
    if not scaffold.in_git_repo(root):
        return [(WARN, name, t("Not a Git repository. Run `git init`, then create a private repository on GitHub and push"))]
    out: List[Check] = []
    env_name = t(".env in Git")
    tracked = _git(root, "ls-files", "--error-unmatch", ".env")
    if tracked and tracked.returncode == 0:
        out.append((NG, env_name, t(".env is committed to Git. Remove it with `git rm --cached .env` and issue new API keys")))
    elif (root / ".env").is_file() and (ignored := _git(root, "check-ignore", "-q", ".env")) and ignored.returncode != 0:
        out.append((NG, env_name, t(".env is not in .gitignore. Fix .gitignore with `./priorwork sync`")))
    remotes = (_git(root, "remote", "-v") or subprocess.CompletedProcess([], 0, "")).stdout.split()
    urls = sorted({u for u in remotes[1::3]})
    if not urls:
        out.append((WARN, name, t("No remote. Publish it as a private repository on GitHub (VS Code: the sidebar's "
                                  "Publish to GitHub; or `gh repo create <name> --private --source=. --push`)")))
    elif not any("github.com" in u for u in urls):
        out.append((WARN, name, t("The remote is not GitHub: {urls}", urls=", ".join(urls))))
    else:
        out.append((OK, name, t("Remote: {urls}", urls=", ".join(urls))))
    return out


def _ssci_not_needed(root: Path) -> bool:
    """サーベイがあり、SSCI で雑誌を判定するもの（社会科学）が 1 つも無い。"""
    surveys = []
    for path in state_dir(root).glob("*.json"):
        try:
            surveys.append(json.loads(path.read_text(encoding="utf-8")).get("discipline"))
        except (OSError, ValueError):
            return False
    return bool(surveys) and all(disciplines.get(d).name != "social" for d in surveys)


def octavo_only_note(root: Path, projects: List[Path]) -> str:
    """サーベイが無く、Octavo のプロジェクトだけがあるワークスペースへの知らせ。"""
    names = ", ".join(str(p.relative_to(root)) if p != root else "." for p in projects[:5]) + (" …" if len(projects) > 5 else "")
    return t("No surveys here, only Octavo {n|project|projects} ({names}). The AGENTS.md here tells every agent session "
             "that this is a Priorwork workspace. If the repository is only for Octavo, keep the surveys in another "
             "workspace (`priorwork export --octavo` delivers them here) and remove AGENTS.md, .priorwork/ and the "
             "skills; otherwise start one with `priorwork new`", n=len(projects), names=names)


def run_checks(root: Path, client: Optional[Any] = None) -> List[Check]:
    """client を渡すと、Semantic Scholar・OpenAlex・Zotero にも接続して確認する。"""
    out: List[Check] = []

    # ワークスペース
    layout = t("Layout")
    missing = [d.relative_to(root) for d in (reports_dir(root), state_dir(root), meta_dir(root)) if not d.is_dir()]
    if missing:
        out.append((WARN, layout, t("Missing directories: {dirs} (create them with `priorwork init`)",
                                    dirs=", ".join(map(str, missing)))))
    else:
        out.append((OK, layout, t("reports/ and .priorwork/ are there ({root})", root=root)))
    if not any(state_dir(root).glob("*.json")):
        projects = octavo.projects_in(root)
        if projects:
            out.append((WARN, t("Surveys here"), octavo_only_note(root, projects)))
    lang = workspace_lang(root)
    out.append((OK, t("Workspace language"), t("{lang} (reports, AGENTS.md and the skills)", lang=lang)))
    out.append((OK, t("Display language"), t("{lang} (PRIORWORK_LANG, or the locale)", lang=i18n.language())))
    agents = t("AGENTS.md and skills")
    note = scaffold.sync_status(root)
    out.append((WARN, agents, note) if note else (OK, agents, t("They match the engine's version")))
    engine = t("Engine version")
    pinned = _pinned_version(root)
    if pinned and pinned != __version__:
        out.append((WARN, engine, t("requirements.txt says {pinned}, but {installed} is installed "
                                    "(`./priorwork upgrade` or `pip install -r requirements.txt`)",
                                    pinned=pinned, installed=__version__)))
    else:
        out.append((OK, engine, __version__ + (t(" (requirements.txt: {pinned})", pinned=pinned) if pinned else "")))

    out.extend(git_checks(root))

    # 設定
    from . import machine
    shared = machine.path()
    from_shared = sorted(k for k, v in machine.SOURCES.items() if v == "machine")
    if shared.is_file():
        out.append((WARN if machine.loose(shared) else OK, t("Settings of this machine"),
                    t("{path}: {keys}", path=shared, keys=", ".join(from_shared) or t("nothing used from it"))
                    + (" | " + t("others can read it: chmod 600 {path}", path=shared) if machine.loose(shared) else "")))
    elif not (root / ".env").is_file():
        out.append((WARN, t("Settings of this machine"), t(
            "Neither {path} nor .env exists. Set your API keys in the settings (VS Code: Priorwork's Settings; "
            "command line: `priorwork settings`); they are saved for the whole machine", path=shared)))
    in_ws = sorted(k for k, v in machine.SOURCES.items() if v == "workspace" and machine.file_key(k) in machine.KEYS)
    if in_ws:
        out.append((OK, ".env", t("These come from the workspace's .env and win over the machine's settings: {keys}",
                                  keys=", ".join(in_ws))))
    if os.environ.get("SEMANTIC_SCHOLAR_API_KEY") or os.environ.get("S2_API_KEY"):
        out.append((OK, "Semantic Scholar", t("An API key is set")))
    else:
        out.append((WARN, "Semantic Scholar", t("No API key. Requests share a public pool, so searches often fail with HTTP 429")))
    if os.environ.get("OPENALEX_API_KEY") or os.environ.get("OPENALEX_MAILTO"):
        out.append((OK, "OpenAlex", t("Set")))
    else:
        out.append((OK, "OpenAlex", t("No key or e-mail (it works, with a daily usage cap)")))

    ssci_name = t("SSCI journal list")
    ssci_list = ssci.get_ssci_list()
    if ssci_list.loaded:
        out.append((OK, ssci_name, t("{file} ({n|# ISSN|# ISSNs})", file=ssci_list.path.name, n=len(ssci_list.issns))))
    elif _ssci_not_needed(root):
        out.append((OK, ssci_name, t("Not set (not needed: no survey is in the social sciences)")))
    else:
        out.append((WARN, ssci_name, t("Not set, so the SSCI status is guessed from the journal name (🟡). "
                                       "Import Clarivate's CSV in the settings (`priorwork settings --import-ssci CSV`)")))

    scie_name = t("SCIE journal list")
    scie_list = ssci.get_scie_list()
    out.append((OK, scie_name, t("{file} ({n|# ISSN|# ISSNs})", file=scie_list.path.name, n=len(scie_list.issns))
                if scie_list.loaded else t("Not set (optional, for medical surveys: `priorwork settings --import-scie CSV`)")))
    out.append((OK, "PubMed", t("Set") if os.environ.get("NCBI_API_KEY")
                else t("No key (optional: it works, at 3 requests a second)")))

    zotero = ZoteroClient.from_env()
    out.append((OK, "Zotero", t("Set") + (" | " + t("may add the included papers to the survey's collection "
                                                   "(ZOTERO_WRITE=1)") if zotero.write else "")) if zotero
               else (OK, "Zotero", t("Not set (optional; with it, priorwork can see what is in Zotero and fetch full texts)")))

    from . import fulltext, scan
    reader = t("PDF reader")
    try:
        engine = fulltext.pdf_engine()
    except fulltext.FulltextError as e:
        out.append((WARN, reader, str(e)))
    else:
        out.append((OK, reader, t("Docling (tables and headings are kept)") if engine == "docling" else
                    t("pypdf (optional: `pip install \"priorwork[docling]\"` reads tables and headings "
                      "with a local model)")))
    from . import ai
    try:
        ep, ai_error = ai.endpoint(), ""
    except ai.AIError as e:
        ep, ai_error = None, str(e)
    scans = t("Scanned PDFs")
    refolio = scan.command()
    if not refolio:
        out.append((OK, scans, t("Cannot be read (optional: `{install}` reads them with Refolio on this machine)",
                                 install=scan.INSTALL)))
    elif scan.too_old(refolio):
        out.append((WARN, scans, scan.too_old(refolio)))
    else:
        out.append((WARN if ai_error else OK, scans, ai_error or (
            t("Read with Refolio (NDLOCR-Lite if `refolio setup --ocr` was run, then the AI model {model} at {url})",
              model=ep.model, url=ep.url) if ep else
            t("Read with Refolio (NDLOCR-Lite, after `refolio setup --ocr`; `refolio doctor` tells whether it is "
              "installed)"))))
    if shutil.which("pandoc"):
        out.append((OK, "pandoc", t("Found (`priorwork export --format docx` works)")))
    else:
        out.append((OK, "pandoc", t("Not found (optional; needed only for Word output, not for HTML)")))

    if client is not None:
        out.extend(_online_checks(client, zotero))
    return out


def _online_checks(client: Any, zotero: Optional[ZoteroClient]) -> List[Check]:
    out: List[Check] = []
    for name, probe in ((t("Semantic Scholar connection"), lambda: client.search("minimum wage employment", limit=1)),
                        (t("OpenAlex connection"), lambda: client.openalex_works(dois=["10.1257/aer.91.5.1369"]))):
        try:
            out.append((OK, name, t("Responded")) if probe() else (WARN, name, t("Responded, but with no results")))
        except Exception as e:  # 接続・認証・レート制限など、原因を問わず診断結果として見せる
            out.append((NG, name, str(e)))
    if zotero:
        try:
            out.append((OK, t("Zotero connection"), t("WebDAV: {status}", status=zotero.check_webdav())))
        except ZoteroError as e:
            out.append((NG, t("Zotero connection"), str(e)))
        if zotero.write:
            try:
                zotero.check_write_access()
                out.append((OK, t("Zotero writing"), t("The API key can write to the library")))
            except ZoteroError as e:
                out.append((NG, t("Zotero writing"), str(e)))
    from . import ai
    try:
        ep = ai.endpoint()
        if ep is not None:
            out.append((OK, t("AI connection"), ai.check(ep)))
    except ai.AIError as e:   # 手元のサーバーが動いていないなど。Refolio は NDLOCR-Lite があればそれで読む
        out.append((WARN, t("AI connection"), str(e)))
    return out
