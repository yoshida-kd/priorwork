"""ほかの分野のサーベイ（--discipline general）: 雑誌を収録リストで判定しない、X・Y の無いカード、専用のレポート。"""

import pytest

from priorwork import check, cli, disciplines, ssci
from priorwork.survey import Survey, SurveyError
from priorwork.workspace import assets_dir


@pytest.fixture
def general(tmp_path):
    def make(lang="en", **kw):
        return Survey.create("Solid-state batteries", "ssb", {}, reports_dir=tmp_path / "reports",
                             state_dir=tmp_path / "state", lang=lang, discipline="general", **kw)
    return make


@pytest.mark.parametrize("journal, issns, types, source, expected", [
    ("Nature Energy", ["2058-7546"], ["article"], "journal", ssci.ARTICLE),
    ("Proceedings of the National Academy of Sciences", ["0027-8424"], ["article"], "journal", ssci.ARTICLE),
    ("American Economic Review", ["0002-8282"], ["JournalArticle"], "journal", ssci.ARTICLE),   # SSCI とは言わない
    ("Neural Information Processing Systems", [], ["JournalArticle", "Conference"], "conference", ssci.CONFERENCE),
    ("Lecture Notes in Computer Science", ["0302-9743"], ["proceedings-article"], "book series", ssci.CONFERENCE),
    ("IEEE Conference on Computer Vision", [], ["other"], "", ssci.CONFERENCE),
    ("Handbook of Batteries", [], ["book-chapter"], "", ssci.VOLUME),
    ("arXiv.org", [], ["Conference"], "repository", ssci.PREPRINT),
    ("", [], [], "", ssci.UNKNOWN),
])
def test_venues_are_judged_by_their_kind_only(journal, issns, types, source, expected):
    assert ssci.classify_venue(journal, issns, types, source)[0] == expected


@pytest.mark.parametrize("lang, labels, section", [
    ("en", ["Question", "Subject / data", "Method"], "Main lines of research"),
    ("ja", ["問い", "対象・データ", "方法"], "主な研究の流れ"),
])
def test_a_general_survey_has_its_own_cards_and_report(general, s2_record, lang, labels, section):
    s = general(lang=lang)
    assert s.discipline is disciplines.GENERAL and s.search_field == "all" and not s.medical
    e, _ = s.upsert(s2_record(), "search")
    s.set_status([e["number"]], "included")
    s.save(), s.render()
    md = s.md_path.read_text(encoding="utf-8")
    assert section in md and all(f"**{x}**" in md for x in labels)
    assert "SSCI" not in md and "social-science" not in md and "**X" not in md
    s.set_card(e["number"], {"rq": "Q?", "data": "Li cells", "method": "DFT", "findings": "3 mS/cm", "limits": "25 C"})
    s.save(), s.render()
    again = Survey.load(str(s.md_path), reports_dir=s.md_path.parent, state_dir=s.json_path.parent)
    fields = again.card_fields()[e["key"]]
    assert (fields["rq"], fields["data"], fields["method"]) == ("Q?", "Li cells", "DFT")
    assert "| Q? | Li cells | DFT |" in s.md_path.read_text(encoding="utf-8")
    with pytest.raises(SurveyError):
        s.set_card(e["number"], {"x": "no such field"})


def test_the_verdict_survives_a_list_and_a_corrected_journal(general, s2_record, tmp_path, monkeypatch):
    s = general()
    e, _ = s.upsert(s2_record(), "search")
    csv = tmp_path / "ssci.csv"
    csv.write_text("Journal title,ISSN\nEconometrica,0012-9682\n", encoding="utf-8")
    monkeypatch.setattr(ssci, "_list_cache", ssci.SSCIJournalList(csv))
    s.fix_record(e["number"], journal_name="Econometrica")
    s.reclassify()
    assert e["record"]["ssci"]["status"] == ssci.ARTICLE


def test_check_says_nothing_about_the_ssci(general, s2_record):
    s = general()
    e, _ = s.upsert(s2_record(), "search")
    s.set_status([e["number"]], "included")
    s.save(), s.render()
    assert not [m for _, m in check.check_survey(s) if "SSCI" in m]


def test_conference_papers_rank_with_journal_articles(general, s2_record):
    s = general()
    article = dict(s2_record(title="A study of one thing"), citation_count=5)
    talk = dict(s2_record(title="A study of another thing"), citation_count=50, journal_name="ICML", issns=[],
                source_type="conference", publication_types=["Conference"])
    ranked = cli.rank_and_filter([s.judge_venue(p) for p in (article, talk)])
    assert [p["ssci"]["status"] for p in ranked] == [ssci.CONFERENCE, ssci.ARTICLE]


def test_indexed_only_is_refused(general):
    with pytest.raises(SurveyError):
        cli.refuse_indexed_only(general(), True)
    cli.refuse_indexed_only(None, True)


def test_a_manuscript_survey_keeps_the_role_field(general, tmp_path):
    (tmp_path / "m.md").write_text("# Draft\n\nText.\n", encoding="utf-8")
    s = general(manuscript=str(tmp_path / "m.md"))
    assert [k for k, _ in s.card_spec][:3] == ["evidence", "role", "rq"] and s.matrix_fields[0] == "role"
    assert "social-science" not in s.md_path.read_text(encoding="utf-8")


@pytest.mark.parametrize("d", disciplines.DISCIPLINES.values(), ids=lambda d: d.name)
def test_each_discipline_fits_together(d):
    # 見出し = 論文・雑誌 + 欄 + 確認レベル。ひな形は両方の言語にあり、章と管理ブロックの数が同じ
    assert len(d.heads) == len(d.matrix) + 3
    en, ja = [(assets_dir(lang) / "templates" / d.template).read_text(encoding="utf-8") for lang in ("en", "ja")]
    for mark in ("<!-- priorwork:synthesis -->", "<!-- BEGIN priorwork:", "\n## "):
        assert en.count(mark) == ja.count(mark) > 0, mark
