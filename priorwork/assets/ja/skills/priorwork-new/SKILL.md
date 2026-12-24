---
name: priorwork-new
description: >-
  Starts a new literature survey (social sciences, clinical research or another field): settles the scope (research question, period, criteria,
  depth), creates reports/YYYYMMDD_<slug>.md with `./priorwork new`, and runs enough searches for the depth.
  Use when a survey on a new topic is needed, or when an existing survey needs more searches.
---

# 新しいサーベイを始める・検索する

ルールは [AGENTS.md](../../../AGENTS.md) に従う。

## 1. 範囲を決める

依頼から次の項目を決める。依頼に無いものは、テーマから妥当な案を自分で決める。進め方が標準か手動なら、作ったあとで範囲を示して止まる（下の 1b）。全自動なら止まらずに進め、最後の報告で「こう決めた」と伝える。

- リサーチクエスチョン（1 文）
- 対象期間（例: 1990-2025。指定が無ければ空でよい）
- 分野（例: 行政学、労働経済学）
- 採用基準（例: 実証研究、国際査読誌）
- 除外基準（例: 理論のみ、WP）
- 英語の slug（例: `minimum_wage_employment`）。やり直しなら元と同じ slug にする（版はエンジンが `20261012_v2_<slug>` と振る。`_v2` を自分で付けない）
- 深さ（`quick` / `full`）: AGENTS.md「深さ」の表で決める。
- 分野: 臨床研究なら `--discipline medical` を付ける（AGENTS.md「医学のサーベイ」）。問いは対象集団・介入または曝露・対照・アウトカムの形で書く。情報科学・AI なら `--discipline cs`、自然科学・工学などそのほかの分野なら `--discipline general` を付ける（AGENTS.md「ほかの分野のサーベイ」）。
- 進め方（`standard` / `auto` / `manual`）: AGENTS.md「進め方」で決める。何も言われなければ `standard`。

```bash
./priorwork new "<テーマ（日本語可）>" --slug <slug> --by "<自分のモデル名>" --mode standard|auto|manual --depth quick|full --question "..." --years "..." --fields "..." --inclusion "..." --exclusion "..." [--languages "..."]
```

`new` は、サーベイを専用のフォルダ `worktrees/<slug>/` に、サーベイの名前のブランチで作る。ワークスペースのフォルダは main のまま。ここから先、そのサーベイのコマンドはすべてそのフォルダで実行する（`cd worktrees/<slug>`。AGENTS.md「Git」）。「このフォルダに作りました」と出たら（Git が無い・まだコミットが無い）、ここで `git switch -c <サーベイ名>`。

`--by` には自分のモデル名（例: `"Gemini 3.1 Pro"`、`"Claude Opus 5.5"`）を書く。

### 1b. 範囲を示して止まる（標準・手動）

作ったら、RQ・期間・分野・採用基準・除外基準・深さを短く示し、依頼に無く自分で決めた点を分けて書いて、答えを待つ。直されたら `./priorwork scope <survey> --question ...` などで直してから 2 に進む。「それでいい」「続けて」と言われたら 2 に進む。

## 2. 検索する

まず、テーマをサブテーマ（概念・対象・手法の切り口）に分ける。full なら 3〜6、quick なら 1〜2。

サブテーマごとに、英語のクエリを 2〜4 本作り、通常の検索と `--bulk` を併用する。`--limit` は付けない（既定が深さに合わせてある）。

```bash
./priorwork search "local government outsourcing staff capacity" --into <survey>
./priorwork search '("contracting out" | outsourcing) + ("local government" | municipal) + (capacity | workforce)' --bulk --into <survey>
```

- `--bulk` の演算子は `+`（AND）・`|`（OR）・`-`（NOT）・`"フレーズ"`。`AND`/`OR` と書いても直されるが、語を詰め込みすぎると 0 件になる。
- 0 件・数件だったクエリは、語を減らす・同義語に変える・`--bulk` を外すなどして検索し直す。
- 検索語の例: 概念の英語表現と同義語、代表的な理論の名前（`"transaction cost"` など）、識別戦略（`"difference-in-differences"`）、対象国・地域。
- 新しいサーベイの検索は、社会科学の外（医学・計算機科学だけなど）の論文を除く（S2 の分野で判定し、分野の無い論文は残す）。社会科学のテーマが自然科学・工学にまたがるなら `./priorwork scope <survey> --search-field all` にする。
- **医学のサーベイでは**、検索語は PubMed と S2 の両方に行く。PubMed のタグが使える（`"heart failure"[MeSH Terms]`、`aspirin[tiab]`、`Randomized Controlled Trial[pt]`。S2 には外して渡す）。普通の語は PubMed が MeSH に対応させ、引用符の語句は書いたとおりに探すので、両方使う。薬のクラスと個々の薬の名前を探し、試験とメタ分析は別に探す。結果には PubMed の研究デザインが出る。
- **ほかの分野（general）のサーベイでは**、すべての分野を残すので、いくつもの分野で使う語はどの分野の論文も拾う。分野や問題を表す語を足す。書籍とプレプリントは `--include-preprints` を付けない限り除かれる。
- **情報科学（cs）のサーベイでは**、プレプリントを残し、被引用数で並べるので、新しい研究が埋もれる。`--sort recent` や `--year` でも検索する。手法・課題・ベンチマークの名前で探す。略語だけ（LoRA、RAG）ではほかの分野の論文も拾うので、主題を表す語を足す。
- 特定の誌に限るとき（「分野の主要誌に限って」など）は、誌ごとに `--journal "<正式な誌名>"` を付ける（誌が名乗る英語の名前。例: `--journal "American Political Science Review" --journal "American Journal of Political Science"`）。ほかの誌の論文は除かれ、件数が表示される。
- 要旨がデータベースに無い論文は、Crossref の要旨で補われる。それでも無い論文は、タイトルと誌名だけで除外せず保留にし、本文で確かめる。
- 有名な論文が分かっていれば `./priorwork add <survey> <DOI>` で直接登録してよい（`get` で書誌を確かめてから）。

`./priorwork status <survey>` が「検索を足す」と出す間は、まだ試していない切り口で検索を足す。

## 3. 次へ

選別（`priorwork-screen`）に進む。手動のときだけ、候補の件数と目立つ論文を伝えて答えを待つ。
