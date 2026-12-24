"""サーベイの分野ごとの設定。カードの欄・マトリクス・レポートのひな形・検索で残す分野・雑誌の判定を 1 か所に置く。

分野を足すときは、ここに Discipline を 1 つ足す（ひな形は assets/{en,ja}/templates/、訳は lang_ja.py）。
欄のキーはどの分野でも同じもの（rq・x・y・data・method・findings・limits・code）から選ぶ。check・書き出し・拡張機能は
キーで読むので、名前と並びだけを変え、要らない欄は省く。ラベルは英語が原文。
"""

from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Tuple

from . import ssci

Fields = List[Tuple[str, str]]

# S2 の分野のうち、検索で残すもの（search_field のキー → 分野）。無いキー（all）は何も落とさない
S2_FIELDS: Dict[str, FrozenSet[str]] = {
    "social": frozenset({"Economics", "Political Science", "Sociology", "Business", "Psychology", "Law", "Geography",
                         "History", "Education", "Linguistics", "Philosophy", "Environmental Science"}),
    "medical": frozenset({"Medicine", "Biology", "Psychology", "Chemistry", "Environmental Science",
                          "Agricultural and Food Sciences"}),
    "cs": frozenset({"Computer Science", "Mathematics", "Engineering"}),
}


@dataclass(frozen=True)
class Discipline:
    name: str
    template: str                        # レポートのひな形（原稿から始めるサーベイは分野によらず manuscript.md）
    tag: str                             # レポートの frontmatter のタグ（空なら付けない）
    search_field: str                    # 新しいサーベイの検索の分野（survey.SEARCH_FIELDS のキー）
    card: Fields                         # カードの記入欄: (キー, ラベル)
    heads: List[str]                     # マトリクスの見出し
    indexed: Optional[Tuple[str, ...]]   # --ssci-only で残す判定。None なら収録リストで判定しない分野
    pubmed: bool = False                 # PubMed も検索し、論文ごとの記録を付ける
    from_fulltext: Tuple[str, ...] = ()  # 要旨だけのカードでは空でよい欄（check が空と言わない）
    preprints: bool = False              # プレプリントを検索から除かず、掲載の種類では並べない

    @property
    def matrix(self) -> List[str]:
        return [k for k, _ in self.card if k not in ("evidence", "memo")]


SOCIAL = Discipline(
    name="social", template="literature_review.md", tag="social-science", search_field="social",
    card=[
        ("evidence", "Evidence"),
        ("rq", "RQ"),
        ("x", "X (explanatory variable / treatment)"),
        ("y", "Y (outcome)"),
        ("data", "Data / sample"),
        ("method", "Identification"),
        ("findings", "Main findings"),
        ("limits", "Limitations"),
        ("memo", "Notes"),
    ],
    heads=["Paper", "Journal", "RQ", "X", "Y", "Data / sample", "Identification", "Main findings", "Limitations",
           "Checked"],
    indexed=ssci.SOCIAL_INDEXED,
)

# 臨床研究。欄の名前が PICO になる
MEDICAL = Discipline(
    name="medical", template="medical_review.md", tag="medicine", search_field="medical",
    card=[
        ("evidence", "Evidence"),
        ("rq", "Clinical question"),
        ("data", "Population / setting"),
        ("x", "Intervention or exposure (and comparator)"),
        ("y", "Outcomes"),
        ("method", "Study design"),
        ("findings", "Main findings (effect sizes with 95% CI)"),
        ("limits", "Limitations"),
        ("memo", "Notes"),
    ],
    heads=["Paper", "Journal", "Question", "Population", "Intervention / exposure", "Outcomes", "Study design",
           "Main findings", "Limitations", "Checked"],
    indexed=ssci.MEDICAL_INDEXED, pubmed=True,
)

# ほかの分野（自然科学・工学・情報科学など）。X・Y を置かず、雑誌は収録リストで判定しない
GENERAL = Discipline(
    name="general", template="general_review.md", tag="", search_field="all",
    card=[
        ("evidence", "Evidence"),
        ("rq", "Question"),
        ("data", "Subject / data"),
        ("method", "Method"),
        ("findings", "Main findings"),
        ("limits", "Limitations"),
        ("memo", "Notes"),
    ],
    heads=["Paper", "Venue", "Question", "Subject / data", "Method", "Main findings", "Limitations", "Checked"],
    indexed=None,
)

# 情報科学・AI。学会論文とプレプリントが中心で、比較対象とベンチマークを聞く
CS = Discipline(
    name="cs", template="cs_review.md", tag="computer-science", search_field="cs",
    card=[
        ("evidence", "Evidence"),
        ("rq", "Problem"),
        ("method", "Method"),
        ("data", "Data / benchmarks"),
        ("x", "Compared with"),
        ("findings", "Main findings"),
        ("limits", "Limitations"),
        ("code", "Code (where it is published)"),
        ("memo", "Notes"),
    ],
    heads=["Paper", "Venue", "Problem", "Method", "Data / benchmarks", "Compared with", "Main findings", "Limitations",
           "Code", "Checked"],
    indexed=None, preprints=True, from_fulltext=("code",),
)

DISCIPLINES: Dict[str, Discipline] = {d.name: d for d in (SOCIAL, MEDICAL, CS, GENERAL)}


def get(name: Optional[str]) -> Discipline:
    """名前 → 分野。discipline を持たない既存のサーベイは social。"""
    return DISCIPLINES.get(name or "social", SOCIAL)
