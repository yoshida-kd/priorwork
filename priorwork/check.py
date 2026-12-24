"""
サーベイの検査（`priorwork check`）。エージェントが書いた内容の取り違え・でっち上げを機械的に拾う。
"""

import re
import unicodedata
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Set, Tuple

from . import ssci
from .fulltext import MIN_CHARS_PER_PAGE, content_chars, incomplete_fulltext, journal_pages, printed_pages
from .i18n import t, tl
from .survey import (
    CANDIDATE, EVIDENCE_ABSTRACT, EVIDENCE_FULLTEXT, EVIDENCE_KEYS, EVIDENCE_UNCHECKED, INCLUDED, MAYBE, Survey,
    SurveyError,
    HYPHENS, ascii_fold, display_surname, evidence_key, evidence_label, extract_blocks, own_arxiv_doi, parse_card_fields, parse_cards, strip_blocks,
    surname, year_labels,
)

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"

# 本文中の著者年引用:
#   叙述型   "Acemoglu et al. (2001)", "Acemoglu, Johnson and Robinson (2001, 2005)", "Dell (2010a, p. 3)"
#   括弧型   "(Dell, 2010)", "(e.g., Dell 2010; Acemoglu et al., 2001a, 2005)"
# 姓の前置詞: 空白で続くもの（"van der Gaag"・"Dal Bó"）と、小文字で始まり "-" や "'" でつながるもの（"ben-Aaron"・"d'Aspremont"・"al-Hassan"）
_PARTICLE = r"(?:[Vv]an|[Vv]on|[Dd]e|[Dd]er|[Dd]en|[Dd]es|du|da|[Dd]i|le|[Ll]a|[Dd]el|[Dd]ella|[Dd]alla|[Dd]al|[Dd]os|das|dei|ten|ter|ben|bin|ibn)"
_NAME = (r"(?:(?:[A-Z][A-Za-z\-]*\s+){1,5}(?:Group|Groups|Collaborators|Collaboration|Consortium|Investigators|Committee|Team|Trialists|Network)\b"
         rf"|(?:{_PARTICLE}\s+){{0,3}}(?:[a-z]{{1,4}}['\-])?[A-Z][A-Za-z'\-]+)")
_AUTHORS = rf"{_NAME}(?:\s+et\s+al\.?|(?:\s*,\s*{_NAME})*,?\s*(?:and|&)\s*{_NAME})?"
_YEAR = r"\d{4}[a-z]?"
_GAP = r"[\s\x00]"   # _fold が日本語などを \x00 にする。「Acemoglu ら (2001)」の「ら」を読み飛ばす
_NARRATIVE_RE = re.compile(rf"\b({_AUTHORS}){_GAP}*\(\s*({_YEAR}(?:\s*[,;]\s*{_YEAR})*)(?:\s*[,:][^()]*)?\s*\)")
_PAREN_RE = re.compile(r"\(([^()]*)\)")
_PAREN_ITEM_RE = re.compile(rf"\b({_AUTHORS}){_GAP}*,?{_GAP}+({_YEAR}(?:\s*,\s*{_YEAR})*)\b")
_YEAR_ITEM_RE = re.compile(r"(\d{4})([a-z]?)")
_DOI_RE = re.compile(r"(?:doi\.org/|doi:\s*)(10\.\d{4,9}/[^\s)\]>|]+)", re.IGNORECASE)
# 著者年引用と同じ形になるが論文ではないもの（組織の報告書・図表番号など）。未登録でも ERROR にせず INFO で伝える
_NON_AUTHOR_WORDS = {
    "bank", "fund", "organization", "organisation", "office", "ministry", "commission", "council", "bureau",
    "agency", "institute", "department", "government", "union", "nations", "census", "survey", "table", "figure",
    "fig", "section", "appendix", "chapter", "wave", "round", "model", "column", "panel", "equation", "act",
}  # May・Law など姓にもなる語は入れない（架空の引用を見逃すため）
_IGNORE_RE = re.compile(r"<!--\s*priorwork:ignore-citation\s+(.+?)\s*\(?\s*(\d{4})[a-z]?\s*\)?\s*-->")

# 先行研究のまとめの節（テンプレートの見出しの直後にある印）。採用論文を引かずに書いていないかを見る
SYNTHESIS_MARK = "<!-- priorwork:synthesis -->"
_LABEL_ONLY = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\S.*[:：]\s*$")
# カードの根拠: ページ（p. 12 / pp. 12-13）、または本文にページ区切りが無いときの「（ページ未確認）」
# 「p. 177, 184-190」のように続くページも一つの参照として読む（後ろのページを数値と取り違えない）
# ページ。英字の付いたもの（The Economic Journal の F107、特集号の S117、e244）も
_PAGE_RE = re.compile(r"\bpp?\.\s*[A-Z]?\d+(?:\s*[-–]\s*[A-Z]?\d+)?(?:\s*[,，]\s*[A-Z]?\d+(?:\s*[-–]\s*[A-Z]?\d+)?)*",
                      re.IGNORECASE)
_PAGE_UNCHECKED_RE = re.compile(r"ページ未確認|page not checked", re.IGNORECASE)
_NUMBER_RE = re.compile(r"(?<![0-9A-Za-z_.])\d[\d,]*(?:\.\d+)?")
_CJK_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
# 本文に手で書いた採用論文の数（「採用した57本」「66 included papers」）。数は付録の記録が正しい
_COUNT_RES = [
    re.compile(r"採用(?:した|された|論文|文献|研究)*(?:は|が|の|数は?)?\s*(?:計|合計|全)?\s*(\d+)\s*(?:本|件|編)"),
    re.compile(r"(\d+)\s*(?:本|件|編)(?:の(?:論文|文献|研究))?を採用"),
    re.compile(r"(\d+)\s+included\s+(?:papers|studies|articles)", re.IGNORECASE),
    re.compile(r"\bincluded?\s+(\d+)\s+(?:papers|studies|articles)", re.IGNORECASE),
    re.compile(r"(\d+)\s+(?:papers|studies|articles)\s+(?:were|are)\s+included", re.IGNORECASE),
]
# 本文と突き合わせるカードの欄（確認レベル・メモ以外）
_CONTENT_FIELDS = ("rq", "x", "y", "data", "method", "findings", "limits")
_EVIDENCE_FIELDS = ("data", "method", "findings")   # ページの根拠を求める欄


class Citation(NamedTuple):
    name: str     # 筆頭著者の姓（照合用: 小文字・アクセントなし）
    year: int
    suffix: str   # 2001a の "a"
    text: str     # 表示用（例: "Acemoglu et al. (2001a)"）

    @property
    def is_non_author(self) -> bool:
        return self.name in _NON_AUTHOR_WORDS or bool(re.fullmatch(r"[A-Z]{2,}", self.text.split(" (")[0].split()[-1]))


Finding = Tuple[str, str]


def _fold(text: str) -> str:
    """アクセントを落とし（Acemoğlu → Acemoglu）、全角の括弧・句読点は半角にし（NFKD）、
    それ以外の非 ASCII 文字（日本語など）は \x00 にする。日本語を単に削除すると「IV、Dell (2010)」が
    「IVDell (2010)」に、空白にすると「IV（2000年代）」が「IV (2000 )」になり、引用と誤認するため。"""
    chars = []
    text = text.translate(str.maketrans({"’": "'", "、": ","})).translate(HYPHENS)
    for ch in unicodedata.normalize("NFKD", text):
        if unicodedata.combining(ch):
            continue
        chars.append(ch if ord(ch) < 128 else "\x00")
    return "".join(chars)


def _citations(authors: str, years: str) -> List[Citation]:
    first = re.split(r"\s+et\s+al|\s*,\s*|\s*(?:\band\b|&)\s*", authors)[0]
    shown = re.sub(r"\s+", " ", authors).strip()
    return [Citation(first.split()[-1].lower(), int(y), suf, f"{shown} ({y}{suf})")
            for y, suf in _YEAR_ITEM_RE.findall(years)]


def find_citations(text: str) -> List[Citation]:
    """本文中の著者年引用を取り出す（筆頭著者の姓・年・a/b の区別）。"""
    text = _fold(text)
    found: List[Citation] = []
    for m in _NARRATIVE_RE.finditer(text):
        found += _citations(m.group(1), m.group(2))
    for m in _PAREN_RE.finditer(text):
        for item in m.group(1).split(";"):
            for im in _PAREN_ITEM_RE.finditer(item):
                found += _citations(im.group(1), im.group(2))
    unique: Dict[Tuple[str, int, str], Citation] = {}
    for c in found:
        unique.setdefault((c.name, c.year, c.suffix), c)
    return sorted(unique.values())


_JOINED_PREFIX_RE = re.compile(r"^[a-z]{1,4}['\-](?=[A-Z])")


def _surname_keys(author: str) -> List[str]:
    """照合に使う姓。"ben-Aaron" のように小文字の前置詞でつながる姓は、前置詞の無い形（"aaron"）でも引けるようにする
    （データベースや本文で前置詞が落ちたり大文字になったりする）。"""
    keys = [surname(author)]
    words = display_surname(author).split()
    if words and _JOINED_PREFIX_RE.match(ascii_fold(words[-1])):
        keys.append(surname(_JOINED_PREFIX_RE.sub("", ascii_fold(words[-1]))))
    return keys


def _not_known_hint(name: str, e: Dict[str, Any]) -> str:
    return t(" — not a sign that it points to another paper. Check that `priorwork get {doi}` gives this paper, then "
             "record it with `priorwork fix {name} {number} --confirm \"<reason>\"`",
             doi=e["record"]["doi"], name=name, number=e["number"])


def _templates(english: str) -> List[re.Pattern]:
    """検索のときに記録した警告（その時の表示の言語で書いてある）を、英日のどちらでも読み返す。"""
    from .lang_ja import MESSAGES
    return [re.compile("^" + re.escape(x).replace(re.escape("{title}"), "(.+)") + "$")
            for x in (english, MESSAGES.get(english, english))]


_ANOTHER_TITLE = _templates("The DOI points to another title: \"{title}\" (verify the DOI)")
_NOT_KNOWN = _templates("OpenAlex does not know the DOI (verify the DOI)")


def _record_warning(w: str, r: Dict[str, Any], label: str, name: str) -> Finding:
    """論文の書誌の警告。副題だけの違いは INFO、OpenAlex が DOI を知らないだけなら WARN、ほかは ERROR。"""
    for pattern in _ANOTHER_TITLE:
        m = pattern.match(w)
        if m and ssci.same_main_title(m.group(1), r.get("title") or ""):
            return INFO, t("{label}: the DOI's title differs only in the subtitle: \"{title}\"", label=label,
                           title=m.group(1))
    if any(p.match(w) for p in _NOT_KNOWN):
        return WARN, f"{label}: ⚠️ {w}"
    return ERROR, f"{label}: ⚠️ {w}"


def ignored_citations(md: str) -> Set[Tuple[str, int]]:
    """`<!-- priorwork:ignore-citation World Bank (2010) -->` で検査から外した引用。"""
    return {(surname(m.group(1)), int(m.group(2))) for m in _IGNORE_RE.finditer(_fold(md))}


def check_survey(survey: Survey, client: Optional[Any] = None) -> List[Finding]:
    return _without_checked_warnings(survey, _check_survey(survey, client))


_LABEL_NUMBER_RE = re.compile(r"^#(\d+)\b")


def _without_checked_warnings(survey: Survey, findings: List[Finding]) -> List[Finding]:
    """`fix --confirm-warning` で確かめたと記録した WARN を外し、外した数を INFO で伝える（ERROR は外さない）。"""
    checked = {e["number"]: e["checked_warnings"] for e in survey.papers if e.get("checked_warnings")}
    kept: List[Finding] = []
    hidden: List[int] = []
    for level, msg in findings:
        m = _LABEL_NUMBER_RE.match(msg)
        if level == WARN and m and any(c["match"] in msg for c in checked.get(int(m.group(1)), [])):
            hidden.append(int(m.group(1)))
            continue
        kept.append((level, msg))
    if hidden:
        kept.append((INFO, t("{n|# warning was|# warnings were} checked by hand and recorded with the reason ({numbers}; "
                             "`priorwork fix SURVEY N --confirm-warning`)", n=len(hidden),
                             numbers=", ".join(f"#{n}" for n in sorted(set(hidden))))))
    return kept


def _check_survey(survey: Survey, client: Optional[Any] = None) -> List[Finding]:
    findings: List[Finding] = []
    md = survey.md_path.read_text(encoding="utf-8")

    try:
        rendered = survey.rendered_markdown(md)
    except SurveyError as e:
        return [(ERROR, str(e))]
    if rendered != md:
        findings.append((WARN, t("The Markdown does not match the state file. Run `priorwork render`")))

    blocks = extract_blocks(md)
    cards = parse_cards(blocks.get("papers", ""))
    included = survey.by_status(INCLUDED)

    # 1. 採用論文ごとの記入状況と警告
    abstract_only = []
    for e in included:
        r, label = e["record"], f"#{e['number']} {e['record']['title'][:50]}"
        for w in r.get("warnings", []):
            findings.append(_record_warning(w, r, label, survey.name))
        if r.get("warnings"):
            findings.append((INFO, t("{label}: if you have checked the details and they are right, record why with "
                                     "`priorwork fix {name} {number} --confirm \"<reason>\"` (a working-paper DOI: add "
                                     "the published version with `priorwork add`, which replaces it)",
                                     label=label, name=survey.name, number=e["number"])))
        fields = parse_card_fields(cards.get(e["key"], ""))
        evidence = fields.get("evidence", "")
        level = evidence_key(evidence) if "evidence" in fields else None
        if level is None:
            findings.append((WARN, t("{label}: the evidence level must be one of {levels}: {value}", label=label,
                                     levels=" / ".join(evidence_label(k, survey.lang) for k in EVIDENCE_KEYS),
                                     value=repr(evidence))))
        elif level == EVIDENCE_UNCHECKED:
            findings.append((WARN, t("{label}: the evidence level is still \"{unchecked}\"", label=label,
                                     unchecked=evidence_label(EVIDENCE_UNCHECKED, survey.lang))))
        elif level == EVIDENCE_ABSTRACT:
            abstract_only.append(e)
        # 要旨にはまず書かれていない欄（コードの公開先など）は、要旨だけのカードなら空でよい
        optional = survey.discipline.from_fulltext if level == EVIDENCE_ABSTRACT else ()
        empty = [k for k in survey.matrix_fields if not fields.get(k) and k not in optional]
        if empty:
            findings.append((WARN, t("{label}: some fields are empty ({fields})", label=label, fields=", ".join(empty))))
        indexed = survey.discipline.indexed
        if survey.medical:
            if r["ssci"]["status"] not in indexed:
                findings.append((INFO, t("{label}: not in MEDLINE or SCIE ({badge})", label=label,
                                         badge=ssci.badge(r["ssci"]["status"]))))
        elif indexed is not None and r["ssci"]["status"] not in indexed:
            findings.append((INFO, t("{label}: not an SSCI journal ({badge})", label=label,
                                     badge=ssci.badge(r["ssci"]["status"]))))
        if r["ssci"]["status"] == ssci.UNREVIEWED:
            findings.append((INFO, t("{label}: a preprint, not peer reviewed. Look for a published version, and say in the "
                                     "text that it is a preprint", label=label)))
        if r.get("retracted"):
            findings.append((ERROR, t("{label}: this paper has been retracted. Exclude it (if the survey is about the "
                                      "retraction itself, say so in your report)", label=label)))

    # 2. 本文中の著者年引用が、登録済みの論文に対応しているか
    registered: Dict[Tuple[str, Any], List[dict]] = {}
    for e in survey.papers:
        r = e["record"]
        for a in r.get("authors", []):
            for name in _surname_keys(a):
                entries = registered.setdefault((name, r.get("year")), [])
                if e not in entries:
                    entries.append(e)
    labels = year_labels(included)
    # カードの記入欄も対象にする（要旨の <details> は論文側の文章なので除く）
    card_text = "\n".join(re.sub(r"<details>.*?</details>", "", body, flags=re.S) for body in cards.values())
    prose = re_blocks_removed(md) + "\n" + card_text
    ignored = ignored_citations(md)
    non_authors = []
    for c in find_citations(prose):
        if (c.name, c.year) in ignored:
            continue
        entries = registered.get((c.name, c.year), [])
        if not entries:
            if c.is_non_author:
                non_authors.append(c.text)
            else:
                findings.append((ERROR, t("The citation \"{cite}\" in the text has no registered paper "
                                          "(check that it exists with `priorwork get`, then register it with `priorwork add`). "
                                          "If it is not a paper for this survey (e.g. a data source named in a card), "
                                          "write `<!-- priorwork:ignore-citation {cite} -->` next to it",
                                          cite=c.text)))
            continue
        adopted = [e for e in entries if e["status"] == INCLUDED]
        if not adopted:
            findings.append((WARN, t("The citation \"{cite}\" in the text is {numbers}, which is not included ({statuses})",
                                     cite=c.text, numbers=", ".join("#" + str(e["number"]) for e in entries),
                                     statuses=", ".join(sorted({e["status"] for e in entries})))))
            continue
        # 筆頭著者と年が同じ採用論文が複数あると、参照文献では 2001a / 2001b で区別している
        same = [e for e in adopted if e["record"].get("authors") and c.name in _surname_keys(e["record"]["authors"][0])]
        suffixed = {labels[e["key"]][-1]: e for e in same if labels[e["key"]][-1:].isalpha()}
        assigned = ", ".join(f"#{e['number']} = {labels[e['key']]}" for e in suffixed.values())
        if c.suffix and c.suffix not in suffixed:
            findings.append((WARN, t("No included paper is \"{year}\" in the citation \"{cite}\"", cite=c.text,
                                     year=f"{c.year}{c.suffix}")
                                   + (f" ({assigned})" if suffixed
                                      else t(" (only one included paper has this author and year, so it needs no a/b)"))))
        elif not c.suffix and len(suffixed) > 1:
            findings.append((WARN, t("The citation \"{cite}\" in the text matches several included papers ({assigned}). "
                                     "Tell them apart as {year}a / {year}b, as the references do",
                                     cite=c.text, assigned=assigned, year=c.year)))
    if non_authors:
        findings.append((INFO, t("Not checked, taken for an organisation or a table/figure number: {cites} "
                                 "(if one is a paper, register it with `priorwork add`)", cites=", ".join(non_authors))))

    # 3. 本文中の DOI が登録済みか
    keys = {e["key"] for e in survey.papers}
    for doi in sorted({d.rstrip(".,;").lower() for d in _DOI_RE.findall(prose)}):
        if f"doi:{doi}" not in keys:
            findings.append((ERROR, t("The DOI {doi} in the text is not registered", doi=doi)))

    # 4. DOI の実在とタイトルの一致を OpenAlex で再確認
    if client is not None:
        with_doi = [e for e in included if e["record"].get("doi")]
        works = {}
        for w in client.openalex_works(dois=[e["record"]["doi"] for e in with_doi], select="doi,title,is_retracted"):
            works[(w.get("doi") or "").lower().replace("https://doi.org/", "")] = w
        for e in with_doi:
            if e["record"].get("warnings") or e.get("confirmed"):
                continue  # 検索時の照合で既に警告済み（上で ERROR として報告している）か、確かめて解除した（fix --confirm）
            w = works.get(e["record"]["doi"].lower())
            label = f"#{e['number']} {e['record']['title'][:50]}"
            if w and w.get("is_retracted") and not e["record"].get("retracted"):
                findings.append((ERROR, t("{label}: this paper has been retracted. Exclude it (if the survey is about "
                                          "the retraction itself, say so in your report)", label=label)))
            if not w and own_arxiv_doi(e["record"]):
                continue
            if not w:
                # 知らないだけで、別の論文を指しているのではない（採用論文の DOI はデータベースから来ている）
                findings.append((WARN, t("{label}: OpenAlex does not know the DOI {doi}", label=label,
                                         doi=e["record"]["doi"]) + _not_known_hint(survey.name, e)))
            elif ssci.same_main_title(w.get("title") or "", e["record"]["title"]):
                if not ssci.same_title(w.get("title") or "", e["record"]["title"]):
                    findings.append((INFO, t("{label}: the DOI's title differs only in the subtitle: \"{title}\"",
                                             label=label, title=w.get("title"))))
            elif not ssci.same_title(w.get("title") or "", e["record"]["title"]):
                findings.append((ERROR, t("{label}: the DOI points to another title: \"{title}\". If the DOI is right, "
                                          "record why with `priorwork fix {name} {number} --confirm \"<reason>\"`",
                                          label=label, title=w.get("title"), name=survey.name, number=e["number"])))

    # 4a. 年がオンライン先行公開の年になっていないか（巻・号のある論文は、掲載号の年で引く）
    if client is not None and hasattr(client, "issue_years"):
        dated = [e for e in included if e["record"].get("doi") and e["record"].get("volume")
                 and e["record"].get("year") and "year" not in (e.get("fixed") or {})]
        years = client.issue_years([e["record"]["doi"] for e in dated])
        if dated and getattr(client, "issue_years_failed", False):
            findings.append((WARN, t("The years of {n|# included paper|# included papers} could not be checked against "
                                     "the journal issues (Crossref did not answer). Run `priorwork check` again later",
                                     n=len(dated))))
        mismatched = 0
        for e in dated:
            issue = years.get(e["record"]["doi"].lower())
            if issue and issue != e["record"]["year"]:
                mismatched += 1
                findings.append((WARN, t("#{number} {title}: registered as {year}, but the journal issue (vol. {volume}) "
                                         "is {issue} — {year} is probably when it came out online. Cite the issue's "
                                         "year: `priorwork fix {name} {number} --year {issue}`",
                                         number=e["number"], title=e["record"]["title"][:50],
                                         year=e["record"]["year"], volume=e["record"]["volume"], issue=issue,
                                         name=survey.name)))
        if mismatched > 1:
            findings.append((INFO, t("To set the years of all {n} to the journal issues at once: "
                                     "`priorwork fix {name} --issue-years` (`--dry-run` shows them first)",
                                     n=mismatched, name=survey.name)))

    # 4b. カードの書き方: サーベイの言語・本文の根拠
    findings += _check_cards(survey, included, cards)

    # 4c. 先行研究のまとめの節が採用論文を引いているか・本文に手で書いた採用数が合っているか
    findings += _check_synthesis(md)
    for n in sorted(_written_counts(re_blocks_removed(md)) - {len(included)}):
        findings.append((WARN, t("The text says {n|# paper is|# papers are} included, but {included} are. Do not write "
                                 "the count by hand (the appendix gives it)", n=n, included=len(included))))

    # 5. 原稿から始めるサーベイ: 原稿が動いていないか（エージェントは原稿を読み直して下書きを書く）
    if survey.manuscript and not (survey.root / survey.manuscript).exists():
        findings.append((WARN, t("The manuscript {path} is not found. If it moved, set it again with "
                                 "`priorwork scope {name} --manuscript <path>`", path=survey.manuscript, name=survey.name)))

    elif survey.manuscript_changed():
        findings.append((WARN, t("The manuscript has changed since it was read ({date}): read it again with "
                                 "`priorwork read {path} --for {name}` and update what it made stale",
                                 date=survey.manuscript_read.get("at", "")[:10], path=survey.manuscript,
                                 name=survey.name)))

    findings += _check_octavo(survey, md)

    # 6. 進捗
    pending = survey.by_status(CANDIDATE, MAYBE)
    if pending:
        findings.append((INFO, t("{n|# candidate is|# candidates are} not screened yet "
                                 "(`priorwork list {name} --status candidate maybe`)", n=len(pending), name=survey.name)))
    if not included:
        findings.append((INFO, t("No paper is included yet")))

    # 7. 深さ（full は網羅性を求める。quick は要旨のみ・スナウボール省略でよいので何も言わない）
    if survey.depth == "full" and included:
        if not any(q["kind"] == "snowball" for q in survey.data["searches"]):
            findings.append((WARN, t("The depth is full, but the citations have not been chased (`priorwork snowball {name}`). "
                                     "If quick is enough, change it with `priorwork scope {name} --depth quick`",
                                     name=survey.name)))
        # full では採用論文すべての本文を読む。要旨のみでよいのは、本文が取れなかった論文だけ
        abstract = evidence_label(EVIDENCE_ABSTRACT, survey.lang)
        fetched = [e for e in abstract_only if e.get("fulltext") and not _unusable_fulltext(survey, e)]
        failed = [e for e in abstract_only if (not e.get("fulltext") and e.get("fulltext_failed"))
                  or (e.get("fulltext") and _unusable_fulltext(survey, e) and not _unread_scan(survey, e))]
        untried = [e for e in abstract_only if not e.get("fulltext") and not e.get("fulltext_failed")]
        if untried:
            findings.append((WARN, t("The depth is full, but {n|# card is|# cards are} \"{abstract}\" without trying the "
                                     "full text (`priorwork fulltext {name} N`): {numbers}", n=len(untried),
                                     abstract=abstract, name=survey.name, numbers=_numbers(untried))))
        if fetched:
            findings.append((WARN, t("The full text was fetched, but {n|# card is|# cards are} still \"{abstract}\" "
                                     "(fill them in from the full text): {numbers}", n=len(fetched), abstract=abstract,
                                     numbers=_numbers(fetched))))
        if failed:
            findings.append((INFO, t("No full text could be found for {numbers}, so {n|its card is|their cards are} "
                                     "\"{abstract}\". Attach the PDF in Zotero (or give it with `--pdf`) to read it",
                                     n=len(failed), abstract=abstract, numbers=_numbers(failed))))

    # 7b. 文字認識しないまま残った画像だけの本文（0.2.5 より前は、文字の無いページを数えずに見逃すことがあった）。
    # 取り直せば Refolio が読む
    unread = [e for e in included if _unread_scan(survey, e)]
    if unread:
        findings.append((INFO, t("The full text of {numbers} is scanned page images that were not recognised (OCR). "
                                 "Fetch {n|it|them} again to recognise the text with Refolio: `priorwork fulltext "
                                 "{name} N --refresh`", n=len(unread), numbers=_numbers(unread), name=survey.name)))

    # 8. 原稿の下書きで引用する論文は、深さによらず本文で確かめる
    if survey.manuscript:
        from .export import cited_papers, draft_section   # export が check を読むので、ここで読む
        try:
            cited = cited_papers(survey, draft_section(md))
        except RuntimeError:
            cited = []
        shallow = [e for e in cited if evidence_key(parse_card_fields(cards.get(e["key"], "")).get("evidence", ""))
                   != EVIDENCE_FULLTEXT]
        if shallow:
            findings.append((WARN, t("The draft of the manuscript cites {n|# paper|# papers} not checked against the "
                                     "full text: {numbers}", n=len(shallow), numbers=_numbers(shallow))))

    # 8b. 補完の一覧: どの項目にも、原稿のどこに足すか（場所）が要る（無いと原稿に取り込めない）
    if survey.purpose == "complete":
        from .export import draft_section
        try:
            items = re.split(r"(?m)^## ", draft_section(md))[1:]
        except RuntimeError:
            items = []
        where = re.compile(r"(?m)^\s*[-*]\s*\*\*(?:場所|Where)\*\*\s*[:：]\s*\S")
        nowhere = [it.splitlines()[0].strip() for it in items
                   if re.search(r"(?m)^(?![-*#\s]).*\S", it.split("\n", 1)[-1]) and not where.search(it)]
        if nowhere:
            findings.append((WARN, t("{n|# item|# items} in what to add to the manuscript {n|does|do} not say where "
                                     "(\"Where\": the section and the sentence quoted): {items}", n=len(nowhere),
                                     items="; ".join(nowhere))))

    # 9. サーベイから派生した文章（講義資料・読書メモなど。priorwork derive）
    from . import derived   # derived が check を読むので、ここで読む
    findings += derived.check(survey)
    return findings


def _check_cards(survey: Survey, included: List[dict], cards: Dict[str, str]) -> List[Finding]:
    """カードがサーベイの言語で書かれているか、「本文確認済」のカードに本文の根拠があるか。"""
    findings: List[Finding] = []
    other_lang, no_text, no_page, short = [], [], [], []
    for e in included:
        if incomplete_fulltext(e):
            short.append(e)
        fields = parse_card_fields(cards.get(e["key"], ""))
        values = [fields[k] for k in _CONTENT_FIELDS if fields.get(k)]
        if values and _wrong_language(values, survey.lang):
            other_lang.append(e)
        if evidence_key(fields.get("evidence", "")) != EVIDENCE_FULLTEXT:
            continue
        if not e.get("fulltext"):
            no_text.append(e)
        evidence = [fields[k] for k in _EVIDENCE_FIELDS if fields.get(k)]
        if evidence and not any(_PAGE_RE.search(v) or _PAGE_UNCHECKED_RE.search(v) for v in evidence):
            no_page.append(e)
        text = _fulltext(survey, e)
        if text is None:
            continue
        label = f"#{e['number']}"
        written = "\n".join(values)
        in_text = _text_numbers(text)
        missing = sorted((n for n in _card_numbers(_drop_known_expressions(written, text, in_text)) if _plain_number(n) not in in_text), key=written.find)
        if missing:
            findings.append((WARN, t("{label}: {values} in the card {n|is|are} not in the full text. Check against the "
                                     "full text, or remove {n|it|them}", label=label, n=len(missing),
                                     values=", ".join(missing[:5]) + (" …" if len(missing) > 5 else ""))))
        printed = printed_pages(text)
        first, last = journal_pages(e["record"])
        # 重ならない範囲か、長さは同じで始まりが違うもの。2 ページまでの差は、表紙の付いた PDF でも出るので見逃す
        if printed and first is not None and (printed[0] > (last or first) or printed[1] < first
                                              or (last and abs(printed[0] - first) > 2
                                                  and printed[1] - printed[0] == last - first)):
            findings.append((WARN, t("{label}: the PDF has the page numbers {printed} printed on it, but the paper is "
                                     "registered as pp. {pages}. If the PDF is the published version, correct them: "
                                     "`priorwork fix {name} {number} --pages {printed}`", label=label,
                                     printed=f"{printed[0]}-{printed[1]}", pages=e["record"].get("pages"),
                                     name=survey.name, number=e["number"])))
        bad_pages = sorted(_bad_pages(written, e, text))
        if bad_pages:
            findings.append((WARN, t("{label}: the card cites {pages}, which {n|is|are} not in the paper",
                                     label=label, n=len(bad_pages), pages=", ".join(f"p. {p}" for p in bad_pages))))
    fulltext = evidence_label(EVIDENCE_FULLTEXT, survey.lang)
    if other_lang:
        findings.append((WARN, t("{n|# card is|# cards are} not written in the language of the report ({language}). "
                                 "Write the cards in it, keeping terms in the original in brackets: {numbers}",
                                 n=len(other_lang), language=t("Japanese") if survey.lang == "ja" else t("English"),
                                 numbers=_numbers(other_lang))))
    if no_text:
        findings.append((WARN, t("{n|# card is|# cards are} \"{fulltext}\", but no full text was fetched for "
                                 "{n|it|them} (`priorwork fulltext`). Read the full text, or set the level to what "
                                 "was actually read: {numbers}", n=len(no_text), fulltext=fulltext,
                                 numbers=_numbers(no_text))))
    if short:
        findings.append((WARN, t("The full text of {numbers} has far fewer pages than the journal pages (perhaps only the "
                                 "publisher's preview). Get the whole PDF and run `priorwork fulltext` again; until then, "
                                 "do not fill the card from it", numbers=", ".join(
                                     f"#{e['number']} ({e['fulltext']['pages']}/{incomplete_fulltext(e)} pp.)"
                                     for e in short))))
    if no_page:
        findings.append((WARN, t("{n|# card is|# cards are} \"{fulltext}\", but the data, identification and findings "
                                 "give no page. Add (p. N), or \"{unchecked}\" when the full text has no page breaks: "
                                 "{numbers}", n=len(no_page), fulltext=fulltext,
                                 unchecked=tl(survey.lang, "(page not checked)"), numbers=_numbers(no_page))))
    return findings


def _wrong_language(values: List[str], lang: str) -> bool:
    """欄の過半がサーベイの言語でない（日本語のレポートに英語だけの欄、英語のレポートに日本語の欄）。"""
    def japanese(v: str) -> bool:
        return bool(_CJK_RE.search(v))
    texts = [v for v in values if re.search(r"[A-Za-z]{3}", v) or japanese(v)]
    if not texts:
        return False
    wrong = [v for v in texts if japanese(v) != (lang == "ja")]
    return len(wrong) * 2 > len(texts)


def _unusable_fulltext(survey: Survey, entry: dict) -> bool:
    """取得した本文が、カードを本文で書けるものでない（出版社のプレビュー・文字の無いスキャン）。
    そういう論文に「本文を取得したのに要旨のみ」と言い続けても、直しようがない。"""
    if incomplete_fulltext(entry):
        return True
    text = _fulltext(survey, entry)
    if not text or not (entry.get("fulltext") or {}).get("page_markers"):
        return False
    pages, chars = content_chars(text)
    return pages >= 2 and chars < MIN_CHARS_PER_PAGE * pages


def _unread_scan(survey: Survey, entry: dict) -> bool:
    """PDF から取った本文が、文字認識していない画像だけのもの（出版社のプレビューは除く）。"""
    info = entry.get("fulltext") or {}
    if not info.get("page_markers") or info.get("ocr") or incomplete_fulltext(entry):
        return False
    text = _fulltext(survey, entry)
    if not text:
        return False
    pages, chars = content_chars(text)
    return pages >= 2 and chars < MIN_CHARS_PER_PAGE * pages


def _fulltext(survey: Survey, entry: dict) -> Optional[str]:
    """取得した本文テキスト（キャッシュが無いマシンでは None）。"""
    path = (entry.get("fulltext") or {}).get("path")
    if not path:
        return None
    p = survey.root / path if not path.startswith("/") else Path(path)
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return None


# 位の付いた数。日本語は "1億2,000万" のように続けて書く
_SCALES = {"千": 10**3, "万": 10**4, "億": 10**8, "兆": 10**12,
           "thousand": 10**3, "million": 10**6, "billion": 10**9, "trillion": 10**12}
_JA_SCALED_RE = re.compile(r"(?<![0-9A-Za-z_.])(?:\d[\d,]*(?:\.\d+)?\s*[千万億兆]\s*)+(?:(?<=[千万億兆])\d[\d,]*)?")
_EN_SCALED_RE = re.compile(r"(\d[\d,]*(?:\.\d+)?)[\s-]*(thousand|million|billion|trillion)", re.IGNORECASE)
_MONTHS = {"10": ("october", "oct"), "11": ("november", "nov"), "12": ("december", "dec")}   # 1 桁の月は突き合わせない
_TENS = ("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_ONES = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
_NUMBER_WORDS = {w: 10 + i for i, w in enumerate(("ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                                  "seventeen", "eighteen", "nineteen"))}
_NUMBER_WORDS.update({w: 20 + 10 * i for i, w in enumerate(_TENS)})
_NUMBER_WORDS.update({f"{w} {o}": 20 + 10 * i + j for i, w in enumerate(_TENS) for j, o in enumerate(_ONES, 1)})
_NUMBER_WORDS_RE = re.compile(r"\b(?:" + "|".join(sorted((w.replace(" ", r"[\s-]+") for w in _NUMBER_WORDS), key=len, reverse=True))
                              + r")\b", re.IGNORECASE)


def _scaled(number: str, unit: str) -> Decimal:
    return Decimal(number.replace(",", "")) * _SCALES[unit.lower()]


def _whole(value: Decimal) -> str:
    return format(value.normalize(), "f")


def _ja_value(expression: str) -> str:
    """"1億2,000万" → "120000000"。"""
    parts = re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*([千万億兆]?)", expression)
    return _whole(sum((_scaled(n, u) if u else Decimal(n.replace(",", "")) for n, u in parts), Decimal(0)))


def _drop_known_expressions(text: str, fulltext: str, in_text: Set[str]) -> str:
    """カードの、本文では別の書き方になっている数（1300万 と 13 million、10月 と October）を除く。"""
    text = unicodedata.normalize("NFKC", text)
    text = _JA_SCALED_RE.sub(lambda m: " " if _ja_value(m.group(0)) in in_text else m.group(0), text)
    text = _EN_SCALED_RE.sub(lambda m: " " if _whole(_scaled(*m.groups())) in in_text else m.group(0), text)
    words = set(re.findall(r"[a-z]+", fulltext.lower())) if re.search(r"1[0-2]\s*月", text) else set()
    return re.sub(r"(?<!\d)(1[0-2])\s*月(?!間)",
                  lambda m: " " if words & set(_MONTHS[m.group(1)]) else m.group(0), text)


def _plain_number(token: str) -> str:
    return token.replace(",", "")


def _card_numbers(text: str) -> Set[str]:
    """カードに書いた数値のうち、本文と突き合わせるもの（ページ・年・1 桁の整数は除く）。"""
    text = _PAGE_RE.sub(" ", unicodedata.normalize("NFKC", text))
    out = set()
    for token in _NUMBER_RE.findall(text):
        token = token.rstrip(",")
        n = _plain_number(token)
        if "." not in n and (len(n) < 2 or (len(n) == 4 and 1800 <= int(n) <= 2099)):
            continue
        out.add(token)
    return out


def _text_numbers(text: str) -> Set[str]:
    """本文に現れる数値（桁区切りを外した形。.35 は 0.35 としても引ける）。"""
    text = unicodedata.normalize("NFKC", text)
    # 1,234 / 1, 234（抽出の空白）/ by35,000federal（空白の詰まった本文）→ 1234
    text = re.sub(r"(?<=\d),\s?(?=\d{3}(?!\d))", "", text)
    # 10 943（空白の桁区切り）。「2015 100 社」のような別の数かもしれないので、つなげる前の数も残す
    joined = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", text)
    found = set(re.findall(r"\d+(?:\.\d+)?|\.\d+", text)) | set(re.findall(r"\d+(?:\.\d+)?|\.\d+", joined))
    found |= {_whole(_scaled(*m)) for m in _EN_SCALED_RE.findall(text)}
    found |= {_ja_value(m.group(0)) for m in _JA_SCALED_RE.finditer(text)}
    found |= {str(_NUMBER_WORDS[re.sub(r"[\s-]+", " ", m.group(0).lower())]) for m in _NUMBER_WORDS_RE.finditer(text)}
    return found | {"0" + m for m in found if m.startswith(".")}


def _bad_pages(text: str, entry: dict, fulltext: str) -> Set[int]:
    """カードが引くページのうち、論文に無いもの。PDF のページ（1〜N）か、掲載誌のページ範囲なら有効。"""
    info = entry.get("fulltext") or {}
    if not info.get("page_markers"):
        return set()
    n_pages = info.get("pages") or len(re.findall(r"^=== page \d+ ===$", fulltext, re.M))
    first, last = journal_pages(entry["record"])
    if first is not None:
        # データベースの範囲が誤っている（"330-330"）こともあるので、PDF のページ数の分は掲載誌のページとして認める
        last = max(last or first, first + n_pages - 1)
    printed = printed_pages(fulltext)
    bad = set()
    for m in _PAGE_RE.finditer(unicodedata.normalize("NFKC", text)):
        for g in re.findall(r"\d+", m.group(0)):
            page = int(g)
            if 1 <= page <= n_pages or (first is not None and first <= page <= last) \
                    or (printed and printed[0] <= page <= printed[1]):
                continue
            if first is None and page > n_pages:
                continue   # 掲載誌のページ範囲が分からない（印刷ページかもしれない）
            bad.add(page)
    return bad


def _check_synthesis(md: str) -> List[Finding]:
    """テンプレートで先行研究のまとめとした節（SYNTHESIS_MARK）が、書かれているのに論文を引いていないか。"""
    findings: List[Finding] = []
    for m in re.finditer(re.escape(SYNTHESIS_MARK), md):
        heading = md.rfind("\n## ", 0, m.start())
        title = md[heading + 4:md.find("\n", heading + 1)].strip() if heading >= 0 else ""
        end = md.find("\n## ", m.end())
        body = re.sub(r"<!--.*?-->", "", md[m.end():end if end >= 0 else len(md)], flags=re.S)
        written = [ln for ln in body.splitlines() if ln.strip() and not _LABEL_ONLY.match(ln)]
        if len(written) == 1 and re.fullmatch(r"\W*(?:対象外|Not covered)\W*", written[0], re.IGNORECASE):
            continue   # 原稿のレポートで、頼まれていない節
        if written and not find_citations("\n".join(written)):
            findings.append((WARN, t("The section \"{section}\" cites no paper. Base it on the included papers and "
                                     "cite them as Author (year)", section=title)))
    return findings


def _written_counts(prose: str) -> Set[int]:
    prose = unicodedata.normalize("NFKC", prose)
    return {int(m.group(1)) for rx in _COUNT_RES for m in rx.finditer(prose)}


def _numbers(entries: List[dict], limit: int = 10) -> str:
    return ", ".join(f"#{e['number']}" for e in entries[:limit]) + (" …" if len(entries) > limit else "")


def re_blocks_removed(md: str) -> str:
    """管理ブロック・front matter・HTML コメントを除いた、人が書いた文章だけを返す。"""
    text = strip_blocks(md)
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def _check_octavo(survey: Survey, md: str) -> List[Finding]:
    """このサーベイを使う Octavo のプロジェクトごとに: サーベイの Zotero のコレクションが、プロジェクトが .bib を
    取るコレクションのどれか（またはその下）か、書き出す文章が引く論文が .bib にあるか。"""
    findings: List[Finding] = []
    for info in survey.octavo_projects:
        findings += _check_one_octavo(survey, md, info)
    return findings


def _check_one_octavo(survey: Survey, md: str, info: dict) -> List[Finding]:
    from .octavo import match_entry, read_bib, within_collection
    findings: List[Finding] = []
    project = info["name"]
    if info.get("missing"):
        return [(WARN, t("The Octavo project {path} is not found. If it moved or was split, link the new "
                         "{n|project|projects} with `priorwork scope {name} --octavo <path>` and remove this link with "
                         "`priorwork scope {name} --unlink-octavo {path}`", path=info["root"], name=survey.name, n=2))]
    theirs = info["zotero_collections"]
    ours = survey.zotero_collection.get("name", "")
    shown = ", ".join(f'"{c}"' for c in theirs)
    # Octavo の zotero_linked（サーベイごとのコレクション）: .bib には入らないが、`octavo bib tidy` が引用された論文を
    # 主のコレクションに足す
    linked = bool(ours) and any(within_collection(ours, c) for c in info.get("zotero_linked") or [])
    if linked:
        pass
    elif theirs and ours and not any(within_collection(ours, c) for c in theirs):
        findings.append((WARN, t("The Zotero collection of the survey (\"{ours}\") is not among those the Octavo "
                                 "project {project} pulls its .bib from ({theirs}), nor under them, so its papers will "
                                 "not reach the .bib. Add it in Octavo (Choose the Zotero Collection), or link the "
                                 "survey to one of them (`priorwork zotero {name} --collection \"<path>\"`)",
                                 ours=ours, project=project, theirs=shown, name=survey.name)))
    elif theirs and not ours:
        findings.append((INFO, t("The Octavo project {project} pulls its .bib from the Zotero collections {theirs}. "
                                 "Link the survey to one of them, or to a collection under one: `priorwork zotero "
                                 "{name} --collection \"<path>\"`", project=project, theirs=shown, name=survey.name)))
    elif ours and not theirs:
        findings.append((INFO, t("The Octavo project {project} does not name its Zotero collections. To pull its .bib "
                                 "from the survey's (\"{ours}\"), add it in Octavo (Choose the Zotero Collection, or "
                                 "`octavo config set zotero_collection \"{ours}\"`)", project=project, ours=ours)))
    if not info["bib_exists"]:
        findings.append((INFO, t("The Octavo project {project} has no .bib yet ({path}). Pull it from Zotero with "
                                 "`octavo bib pull`", project=project, path=info["bib"])))
        return findings
    entries = read_bib(Path(info["bib"]))
    absent = [e for e in survey.by_status(INCLUDED) if match_entry(e["record"], entries) is None]
    from .export import cited_papers, octavo_citations, octavo_text, unconverted_citations
    try:
        cited = {e["key"] for e in cited_papers(survey, octavo_text(survey, md))}
    except RuntimeError:
        cited = set()
    in_text = [e for e in absent if e["key"] in cited]
    if in_text and linked:
        findings.append((WARN, t("The text written for the Octavo project {project} cites {n|# paper|# papers} not in "
                                 "its .bib: {numbers}. The survey's collection is linked there, so in Octavo run "
                                 "`octavo bib tidy --apply` (it adds cited papers to the main collection), then "
                                 "`octavo bib pull`. Nothing to correct in this survey", project=project, n=len(in_text), numbers=_numbers(in_text))))
    elif in_text:
        findings.append((WARN, t("The text written for the Octavo project {project} cites {n|# paper|# papers} not in "
                                 "its .bib: {numbers}. Add {n|it|them} to its Zotero collection, then run "
                                 "`octavo bib pull` in Octavo. Nothing to correct in this survey",
                                 project=project, n=len(in_text), numbers=_numbers(in_text))))
    try:
        entries = read_bib(Path(info["bib"])) if info.get("bib_exists") else []
        left = unconverted_citations(octavo_citations(octavo_text(survey, md), survey, entries)[0]) if entries else []
    except RuntimeError:
        left = []
    ignored = ignored_citations(md)
    left = [c for c in left if (surname(c.split(" (")[0].split()[-1]), int(re.search(r"\d{4}", c).group())) not in ignored]
    if left:
        findings.append((WARN, t("{n|# citation|# citations} in the text for the Octavo project {project} cannot become "
                                 "[@key]: {citations}. Write {n|it|them} as in the report's references",
                                 n=len(left), project=project, citations="; ".join(left[:10]))))
    rest = [e for e in absent if e["key"] not in cited]
    if rest:
        findings.append((INFO, t("{n|# included paper is|# included papers are} not in the .bib of the Octavo project "
                                 "{project}: {numbers}", n=len(rest), project=project, numbers=_numbers(rest))))
    return findings
