"""情報科学・AI のサーベイ（--discipline cs）: プレプリントを残す、DOI の無い学会、コードの欄。"""

import pytest

from priorwork import check, cli, ssci
from priorwork.api import LiteratureClient, from_s2
from priorwork.fulltext import oa_pdf_urls
from priorwork.i18n import t
from priorwork.survey import Survey, off_field
from tests.conftest import s2_paper


@pytest.fixture
def make(tmp_path):
    def _make(discipline="cs", **kw):
        return Survey.create("LLM", "llm", {}, reports_dir=tmp_path / discipline, state_dir=tmp_path / f"s_{discipline}",
                             lang="en", discipline=discipline, **kw)
    return _make


def arxiv(title="Scaling Laws for Neural Language Models", conference="", doi="10.48550/arXiv.2001.08361", cites=9):
    raw = s2_paper(title=title, doi=doi, journal="ArXiv")
    raw["journal"] = {"name": "ArXiv"}
    raw["publicationVenue"] = {"name": conference, "type": "conference"} if conference else None
    raw["externalIds"] = {"ArXiv": "2001.08361", **({"DOI": doi} if doi else {})}
    raw["publicationTypes"] = ["JournalArticle"]
    raw["citationCount"] = cites
    return from_s2(raw)


def test_preprints_stay_and_sort_by_citations(make, s2_record):
    s = make()
    papers = [s.judge_venue(p) for p in (dict(s2_record(title="A published paper"), citation_count=5), arxiv(cites=900))]
    ranked = cli.rank_and_filter(papers, by_tier=not s.discipline.preprints)
    assert [p["ssci"]["status"] for p in ranked] == [ssci.UNREVIEWED, ssci.ARTICLE]


def test_preprints_stay_out_of_a_general_survey(make):
    assert cli.rank_and_filter([make("general").judge_venue(arxiv())]) == []


@pytest.mark.parametrize("discipline", ["cs", "general"])
def test_a_conference_without_dois_is_not_a_preprint(make, discipline):
    rec = make(discipline).judge_venue(arxiv(conference="International Conference on Learning Representations"))
    assert rec["ssci"]["status"] == ssci.CONFERENCE
    assert rec["journal_name"] == "International Conference on Learning Representations" and len(rec["notes"]) == 1


def test_a_social_survey_keeps_none_of_it(make):
    e, _ = make("social").upsert(arxiv(conference="ICLR"), "search")
    assert e["record"]["ssci"]["status"] == ssci.PREPRINT
    assert not {"s2_conference", "arxiv_id", "venue_only"} & set(e["record"])


def test_a_published_version_replaces_the_preprint(make, s2_record):
    s = make()
    e, _ = s.upsert(arxiv(), "search")
    again, new = s.upsert(s2_record(title="Scaling Laws for Neural Language Models", doi="10.1/pub", year=e["record"]["year"]),
                          "search")
    assert not new and again["record"]["doi"] == "10.1/pub" and again["record"]["ssci"]["status"] == ssci.ARTICLE


def test_the_arxiv_doi_is_used_only_when_asked(monkeypatch):
    monkeypatch.setattr(LiteratureClient, "_openalex", lambda self, path, params: {"results": []})
    client = LiteratureClient(use_cache=False)
    assert client._verify_with_openalex([arxiv(doi="")])[0]["doi"] == ""
    client.arxiv_dois = True
    assert client._verify_with_openalex([arxiv(doi="")])[0]["doi"] == "10.48550/arXiv.2001.08361"


def test_an_arxiv_doi_openalex_lacks_gives_no_warning(make):
    s, rec = make(), arxiv()
    rec["warnings"].append(t("OpenAlex does not know the DOI (verify the DOI)"))
    e, _ = s.upsert(rec, "search")
    s.set_status([e["number"]], "included")
    s.save(), s.render()
    assert e["record"]["warnings"] == []

    class Client:
        def openalex_works(self, **kw):
            return []
    messages = [m for _, m in check.check_survey(s, Client())]
    assert not [m for m in messages if "OpenAlex" in m] and [m for m in messages if "preprint" in m or "プレプリント" in m]


def test_the_arxiv_pdf_is_the_last_resort():
    class Client:
        def openalex_works(self, **kw):
            return []
    rec = dict(arxiv(), oa_pdf="https://example.org/a.pdf")
    assert oa_pdf_urls(rec, Client()) == [("https://example.org/a.pdf", ""),
                                          ("https://arxiv.org/pdf/2001.08361", "submittedVersion")]


def test_the_code_field_and_the_report(make):
    s = make()
    e, _ = s.upsert(arxiv(), "search")
    s.set_status([e["number"]], "included")
    s.set_card(e["number"], {"x": "GPT-2", "code": "https://github.com/a/b"})
    s.save(), s.render()
    md = s.md_path.read_text(encoding="utf-8")
    assert "## 3. Benchmarks and evaluation" in md and "SSCI" not in md and "computer-science" in md
    assert "| GPT-2 |" in md and "| https://github.com/a/b |" in md
    assert s.card_fields()[e["key"]]["code"] == "https://github.com/a/b"


def test_the_cs_field_filter(s2_record):
    assert not off_field(dict(s2_record(), fields=["Computer Science"]), "cs")
    assert off_field(dict(s2_record(), fields=["Medicine"]), "cs") and not off_field(dict(s2_record(), fields=["Medicine"]), "all")
