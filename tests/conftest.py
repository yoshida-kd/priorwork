import os

import pytest

# このマシンの設定ファイル（~/.config/refolio/env）を読まない。priorwork の import（api が .env と一緒に読む）より前に
os.environ["REFOLIO_CONFIG"] = os.path.join(os.path.dirname(__file__), "no-such-dir", "env")

from priorwork import api, cli, fulltext, machine, ssci, survey, workspace, zotero
from priorwork.api import from_openalex, from_s2


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    """ユーザーの SSCI リスト・reports/・状態ファイル・キャッシュ・.env に依存しないようにする。"""
    monkeypatch.setattr(ssci, "_list_cache", ssci.SSCIJournalList(None))
    monkeypatch.setattr(survey, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(survey, "ROOT", tmp_path)
    # cli の既定の場所もここに。開発のリポジトリ（Git）のままだと、`new` がそこに worktree を作ってしまう
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    workspace.save_config(tmp_path, {"lang": "ja"})        # 既存のテストは日本語のワークスペースを見ている
    monkeypatch.setattr(survey, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(api, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(fulltext, "FULLTEXT_DIR", tmp_path / "fulltext")
    monkeypatch.setattr(zotero, "INDEX_PATH", tmp_path / "zotero" / "index.json")
    monkeypatch.setenv("PRIORWORK_NO_CACHE", "1")
    # 既存のテストは日本語の表示を見ている。英語は test_english.py などで言語を指定して確かめる
    monkeypatch.setenv("PRIORWORK_LANG", "ja")
    # Crossref（要旨の補完）に接続しない。確かめるテストは _crossref を差し替える
    monkeypatch.setattr(api.LiteratureClient, "_crossref", lambda self, path, params: {"message": {"items": []}})
    # OpenAlex にも接続しない（誌を指定した検索・雑誌版を探す照会が引く）。確かめるテストは _openalex を差し替える

    def no_openalex(self, path, params):
        raise api.ApiError("OpenAlex", "not reachable in tests")
    monkeypatch.setattr(api.LiteratureClient, "_openalex", no_openalex)
    def no_pubmed(self, path, params, raw=False):
        raise api.ApiError("PubMed", "not reachable in tests")
    monkeypatch.setattr(api.LiteratureClient, "_pubmed", no_pubmed)
    def no_europepmc(self, path):
        raise api.ApiError("EuropePMC", "not reachable in tests")
    monkeypatch.setattr(api.LiteratureClient, "_europepmc", no_europepmc)
    for var in ("ZOTERO_API_KEY", "ZOTERO_USER_ID", "ZOTERO_WEBDAV_URL"):  # 本物の Zotero に接続しない
        monkeypatch.delenv(var, raising=False)
    for var in ("PRIORWORK_AI_URL", "PRIORWORK_AI_MODEL", "PRIORWORK_AI_ALLOW"):  # 手元の AI のサーバーにも接続しない
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("REFOLIO_CONFIG", str(tmp_path / "machine" / "env"))   # テストごとのマシンの設定
    monkeypatch.setattr(machine, "SOURCES", {})
    monkeypatch.setattr("priorwork.scan.command", lambda: None)   # 手元の refolio を動かさない
    yield


def s2_paper(title="Minimum Wages and Low-Wage Jobs", doi="10.1/abc", journal="Journal of Politics", year=2019,
             authors=("Doruk Cengiz", "Arindrajit Dube"), citations=100, **extra):
    raw = {
        "paperId": "a" * 40,
        "title": title,
        "authors": [{"name": a} for a in authors],
        "year": year,
        "venue": journal,
        "journal": {"name": journal, "volume": "10", "pages": "1-20"},
        "publicationVenue": {"name": journal, "type": "journal"},
        "externalIds": {"DOI": doi} if doi else {},
        "citationCount": citations,
        "publicationTypes": ["JournalArticle"],
        "abstract": "We study minimum wages.",
    }
    raw.update(extra)
    return raw


def openalex_work(title="Minimum Wages and Low-Wage Jobs", doi="10.1/abc", journal="Journal of Politics",
                  issns=("0022-3816",), source_type="journal", work_type="article", year=2019, wid="W1",
                  authors=("Doruk Cengiz", "Arindrajit Dube"), citations=100, referenced=()):
    return {
        "id": f"https://openalex.org/{wid}",
        "doi": f"https://doi.org/{doi}" if doi else None,
        "title": title,
        "publication_year": year,
        "type": work_type,
        "authorships": [{"author": {"display_name": a}} for a in authors],
        "primary_location": {"source": {"display_name": journal, "issn": list(issns), "type": source_type}},
        "biblio": {"volume": "134", "issue": "3", "first_page": "1405", "last_page": "1454"},
        "cited_by_count": citations,
        "referenced_works": [f"https://openalex.org/{r}" for r in referenced],
        "abstract_inverted_index": {"Hello": [0], "world": [1]},
    }


@pytest.fixture
def s2_record():
    def make(**kw):
        return from_s2(s2_paper(**kw))
    return make


@pytest.fixture
def oa_record():
    def make(**kw):
        return from_openalex(openalex_work(**kw))
    return make
