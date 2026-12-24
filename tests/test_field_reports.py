"""実際のサーベイと試作のサーベイで見つかった点の直し（0.2.7 の後）: 数の書き方の違い・印刷されたページ・複合姓・
章の書き込み・要旨だけのカードの空欄。"""

import json

import pytest

from priorwork import check, cli
from priorwork.fulltext import decode_glyph_codes, printed_pages
from priorwork.survey import (
    Survey, SurveyError, author_short, display_name, find_section, section_text, sections_of, with_section,
)


def missing(card, text):
    in_text = check._text_numbers(text)
    return {n for n in check._card_numbers(check._drop_known_expressions(card, text, in_text)) if check._plain_number(n) not in in_text}


@pytest.mark.parametrize("card, text", [
    ("注釈 1300万件", "over 13 million annotations"),
    ("1,300 万件の注釈", "over13million annotations"),
    ("1億2,000万人", "120 million people"),
    ("2.5億ドル", "$250,000,000"),
    ("13 million labels", "1,300万件のラベル"),
    ("2017年10月に実施", "conducted in October 2017"),
    ("12月と11月", "in Nov. and December"),
    ("30 か国", "thirty countries"),
    ("25 の自治体", "twenty-five municipalities"),
    ("1300 万円", "1300 万円"),
])
def test_the_same_number_written_another_way_is_found(card, text):
    assert missing(card, text) == set()


@pytest.mark.parametrize("card, text, left", [
    ("1400万件", "13 million annotations", {"1400"}),
    ("2017年10月", "conducted in May 2017", {"10"}),
    ("10 か月間", "in October", {"10"}),
    ("0.35 と 48", "0.35", {"48"}),
])
def test_a_wrong_number_is_still_caught(card, text, left):
    assert missing(card, text) == left


def paged(first, n=6, line="Journal of Tests\nbody text 2019\n{}"):
    return "\n\n".join(f"=== page {i + 1} ===\n" + line.format(first + i) for i in range(n))


def test_printed_page_numbers_are_read():
    assert printed_pages(paged(330)) == (330, 335)
    assert printed_pages(paged(330, line="{} JOURNAL OF TESTS\nbody\nend of page")) == (330, 335)
    assert printed_pages(paged(1)) is None                                  # PDF のページと同じ
    assert printed_pages(paged(330, n=3)) is None                           # 少なすぎる
    assert printed_pages(paged(330) + "".join(f"\n\n=== page {i} ===\n" for i in range(7, 20))) == (330, 348)
    assert printed_pages("\n\n".join(f"=== page {i} ===\ntext\n2019" for i in range(1, 9))) is None
    assert printed_pages(paged(43, line="/C70/C52\n/C74/C124/C52/C{}")) is None


@pytest.mark.parametrize("pages, said", [("340-345", True), ("331-336", False), ("330-335", False), ("332-337", False),
                                         ("500-512", True), ("", False)])
def test_check_compares_the_printed_pages_with_the_record(tmp_path, s2_record, pages, said):
    s = Survey.create("T", "t", {}, reports_dir=tmp_path / "reports", state_dir=tmp_path / ".priorwork" / "surveys", lang="en")
    e, _ = s.upsert(dict(s2_record(), pages=pages), "search")
    s.set_status([e["number"]], "included")
    path = tmp_path / "ft.txt"
    path.write_text(paged(330), encoding="utf-8")
    e["fulltext"] = {"path": str(path), "source": "oa:x", "pages": 6, "chars": 900, "page_markers": True}
    s.set_card(e["number"], {"evidence": "fulltext", "rq": "Q", "x": "X", "y": "Y", "data": "D (p. 331)", "method": "M (p. 332)",
                             "findings": "F (p. 335)", "limits": "L"})
    s.save(), s.render()
    messages = [m for _, m in check.check_survey(s)]
    assert any("--pages 330-335" in m for m in messages) == said
    assert not any("p. 331" in m for m in messages)       # 印刷されたページは、登録のページが誤っていても有効


def test_a_compound_surname_can_be_corrected(tmp_path, s2_record):
    s = Survey.create("T", "t", {}, reports_dir=tmp_path / "r", state_dir=tmp_path / "s", lang="en")
    e, _ = s.upsert(s2_record(), "search")
    s.set_status([e["number"]], "included")
    s.fix_record(e["number"], authors=["Audinet de Pieuchon, Nicolas", "Van de Ven, Andrew H.", "Lucas, Robert"])
    assert e["record"]["authors"] == ["Audinet de Pieuchon, Nicolas", "Andrew H. Van de Ven", "Robert Lucas"]
    assert author_short(e["record"]["authors"]) == "Audinet de Pieuchon et al."
    s.save(), s.render()
    md = s.md_path.read_text(encoding="utf-8")
    assert "Audinet de Pieuchon et al. (2019)" in md and "- Nicolas Audinet de Pieuchon, Andrew H. Van de Ven, Robert Lucas" in md
    s.md_path.write_text(with_section(md, find_section(md, "4"), "- Audinet de Pieuchon et al. (2019) find it."), encoding="utf-8")
    assert not [m for level, m in check.check_survey(s) if level == check.ERROR]
    assert display_name("Lucas, Jr.") == "Lucas, Jr." and display_name("Robert Lucas") == "Robert Lucas"


def test_section_text_is_replaced_and_the_marks_stay(tmp_path):
    s = Survey.create("T", "t", {}, reports_dir=tmp_path / "r", state_dir=tmp_path / "s", lang="ja")
    md = s.md_path.read_text(encoding="utf-8")
    new = with_section(md, find_section(md, "2"), "### 流れ\n\n- 本文")
    sec = find_section(new, "2")
    assert section_text(new, sec) == "### 流れ\n\n- 本文"
    assert "<!-- priorwork:synthesis -->" in new[sec["start"]:sec["end"]] and "<!-- 書く内容" in new[sec["start"]:sec["end"]]
    assert [x["title"] for x in sections_of(new)] == [x["title"] for x in sections_of(md)]
    assert with_section(new, sec, "### 流れ\n\n- 本文") == new           # もう一度書いても変わらない
    assert find_section(md, "研究の空白")["number"] == 5
    for ref, text in (("7", "x"), ("2", "## 見出し"), ("2", "<!-- BEGIN priorwork:matrix -->"), ("99", "x"), ("研究", "x")):
        with pytest.raises(SurveyError):
            with_section(md, find_section(md, ref), text)


def test_section_command(tmp_path, monkeypatch, capsys):
    s = Survey.create("T", "t", {}, reports_dir=tmp_path / "r", state_dir=tmp_path / "s", lang="en")
    monkeypatch.setattr(cli.Survey, "load", classmethod(lambda cls, ref, **kw: s))
    text = tmp_path / "x.md"
    text.write_text("- New text\n", encoding="utf-8")
    cli.main(["section", "t", "5", "--file", str(text), "--json"])
    assert json.loads(capsys.readouterr().out) == {"survey": s.name, "title": "5. Gaps in the literature", "changed": True}
    cli.main(["section", "t", "gaps"])
    assert capsys.readouterr().out.strip() == "- New text"
    cli.main(["section", "t", "--json"])
    rows = json.loads(capsys.readouterr().out)["sections"]
    assert rows[5]["characters"] == len("- New text") and rows[0]["managed"]


def test_an_abstract_card_may_leave_the_code_empty(tmp_path, s2_record):
    s = Survey.create("T", "t", {}, reports_dir=tmp_path / "r", state_dir=tmp_path / "s", lang="en", discipline="cs")
    e, _ = s.upsert(s2_record(), "search")
    s.set_status([e["number"]], "included")
    s.set_card(e["number"], {k: "text" for k in ("rq", "method", "data", "x", "findings", "limits")} | {"evidence": "abstract"})
    s.save(), s.render()
    empty = lambda: [m for _, m in check.check_survey(s) if "code" in m]   # noqa: E731
    assert not empty()
    s.set_card(e["number"], {"evidence": "fulltext"})
    s.save(), s.render()
    assert empty()


def test_glyph_codes_are_decoded():
    word = "".join(f"/C{ord(c)}" for c in "Cornell")
    assert decode_glyph_codes(" ".join([word] * 20)).split() == ["Cornell"] * 20
    assert decode_glyph_codes("see /C67/C111 here") == "see /C67/C111 here"
