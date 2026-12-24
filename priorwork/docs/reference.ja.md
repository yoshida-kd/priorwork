# Priorwork リファレンス

> これはリファレンスの原稿。読むなら **<https://yoshida-kd.github.io/priorwork/ja/reference/>** で。 <!-- pages:skip -->

このページは、Priorwork のワークスペースで作業する **AI エージェント**と、細かいところまで知りたい人のためのものだ。VS Code から Priorwork を使う人は、[手引き](https://yoshida-kd.github.io/priorwork/ja/guide/)を読めば足りる。

同じ文章が Priorwork に同梱されていて、入っている版に合ったものが読める:

```bash
./priorwork docs                     # 節の一覧
./priorwork docs 5.2                 # 番号で1つの節
./priorwork docs zotero              # 見出しの言葉で
./priorwork docs --search snowball   # その言葉が出てくる節すべて
./priorwork docs --all               # 全部
```

`--lang en` で英語になる（既定は表示の言語）。**サーベイの進め方**はワークスペースの `AGENTS.md` とスキルにあり、このページは各コマンドが何をするかを書いたものだ。

---

## 1. 決まりと置き場所

### 1.1 決まり

- 採否と範囲には必ず理由を残す。利用者の採否や修正は覆さない。
- サーベイの進め方（標準・全自動・手動）が止まると決めた所で止まり、その間は自分で決める。
- 文章で触れる論文はすべて登録する。著者・年・DOI を記憶から書かない。
- カードには要旨か本文に書かれていることだけを書き、確認レベルを更新する。
- 利用者に論文を示すときは「著者 (年)」で、番号では示さない。
- 終わったと言う前に `./priorwork check` を実行する。
- Zotero への書き込みは `./priorwork zotero --add`（と `fulltext` が添付する文字認識の本文）だけで、許されているとき（`ZOTERO_WRITE=1`）だけだ。
- Git では、サーベイ名のブランチで作業し、コミット・push して PR を作る。マージはしない。
- Priorwork 自体のファイル（`.venv` の中）、`AGENTS.md`、スキルは開かず、直さない。そのワークスペースだけの指示は `AGENTS.local.md` にある。

### 1.2 ワークスペースの中身

```text
my-surveys/
├── reports/                 # レポート（作業用の .md、書き出した .html、原稿の下書き .draft.md など）
├── manuscripts/             # 起点にする原稿とその図表（論文ごとのフォルダ。読むだけ）
├── AGENTS.md, CLAUDE.md     # エージェント向けの指示（自動で更新。直さない）
├── AGENTS.local.md          # このワークスペースだけの指示（自由に書く）
├── .agent/skills/           # 工程ごとのスキル（.claude/skills からも見える）
├── priorwork                # ./priorwork（エージェントが実行するもの）
├── requirements.txt         # エンジンの版（priorwork==X.Y.Z）
├── .env                     # このワークスペースだけの設定。~/.config/refolio/env より優先（Git に載せない）
└── .priorwork/
    ├── config.json          # ワークスペースの言語
    ├── surveys/             # サーベイごとの状態（Git に載せる）
    ├── requests/            # Octavo からの依頼
    ├── cache/               # 本文、Zotero の索引（Git に載せない）
    └── data/                # SSCI リスト（Git に載せない）
```

| ファイル | 中身 | 書き換え |
| :--- | :--- | :--- |
| `reports/YYYYMMDD_<slug>.md` | 作業用のレポート（やり直したサーベイは `YYYYMMDD_v2_<slug>.md`） | 文章とカードの欄は手かエージェントで書く。`<!-- BEGIN priorwork:… -->` から `<!-- END priorwork:… -->` までは作り直される |
| `.priorwork/surveys/YYYYMMDD_<slug>.json` | 候補、採否と理由（履歴付き）、検索の記録、範囲、深さ、進め方、Zotero のコレクション | `./priorwork` を通してだけ |

以下のコマンドの `SURVEY` は、拡張子を除いたファイル名か slug（やり直したサーベイは版付きで `v2_<slug>`）。

### 1.3 状態を調べる

```bash
./priorwork status                   # すべてのサーベイと、ほかのブランチのサーベイ
./priorwork status SURVEY            # 進み具合と次の工程
./priorwork list SURVEY --status candidate maybe
./priorwork doctor --online          # 設定と接続
```

たいていのコマンドは `--json` で JSON を出す。

---

## 2. サーベイ

### 2.1 作る・範囲を決める

```bash
./priorwork new "<topic>" --slug <slug> --by "<model>" --mode standard --depth full --question "..."
./priorwork scope SURVEY --question "..." --years 2000-2025 --fields "..." --inclusion "..." --exclusion "..."
./priorwork scope SURVEY --go-on     # 利用者が範囲を確かめた: 先へ進む
```

- `--slug` は英語のファイル名（`minimum_wage_employment`）。レポートは `reports/YYYYMMDD_<slug>.md` になる。同じ slug の2つ目は `YYYYMMDD_v2_<slug>` と番号が付く。
- `--by` は書いたモデルを記録する（監査は同じモデルを断る）。
- `--search-field social|medical|cs|all`: その分野の外の検索結果を除く（既定は `social`。医学のサーベイでは `medical`）。
- `--discipline medical`（`new` のみ）: 臨床のサーベイ。[2.4](#24-医学のサーベイ) を参照。
- `--discipline cs` か `general`（`new` のみ）: 情報科学・AI、またはほかの分野のサーベイ。[2.6](#26-ほかの分野のサーベイ) を参照。
- `--languages "..."`: ある言語の文献を対象外にするとき（例: 「英語のみ。日本語の文献は対象外」）に書く。レポートの範囲に出る。書かなければ何も出ない。

### 2.2 進め方と深さ

| 進め方 | 止まる所 |
| :--- | :--- |
| `standard`（既定） | 範囲を決めたところと、カードを書く前（利用者が Zotero に論文を集めるため） |
| `auto` | 止まらない |
| `manual` | 工程ごと。採否も、待つ前提の提案になる |

| | `quick` | `full` |
| :--- | :--- | :--- |
| 検索 | 2〜3 本、各 10 件 | 下位テーマごとに 2〜4 本、各 25 件。候補 100 件以上が目安 |
| 引用をたどる | 任意 | 行う |
| カード | 要旨でよい | 採用論文はすべて本文で確かめる（本文が見つからないときだけ要旨） |
| 文章 | 概観と比較表 | 背景、理論、論争、空白 |

進め方はサーベイに記録される。`AGENTS.local.md` の進め方（「進め方: 全自動」）は新しいサーベイに効く。

### 2.3 やり直しとアーカイブ

```bash
./priorwork archive SURVEY           # 一覧から隠す。ファイルは残る
./priorwork archive SURVEY --undo
./priorwork status --archived
```

### 2.4 医学のサーベイ

`./priorwork new "<テーマ>" --slug <slug> --discipline medical` で、臨床研究のサーベイを作る。後からは変えられない。ワークスペースのほかのサーベイはそのまま。

| | 社会科学（既定） | 医学 |
| :--- | :--- | :--- |
| 検索 | Semantic Scholar・OpenAlex | PubMed と Semantic Scholar（`--source`）。片方が失敗すれば、もう片方の結果 |
| 検索語 | `+ \| -`、`"語句"` | 同じものに加え、PubMed のタグ（`[tiab]`、`[MeSH Terms]`、`[pt]`） |
| 雑誌 | ✅ SSCI、🟡、⚪ | ✅ MEDLINE（論文の PubMed の記録）、✅ SCIE（`settings --import-scie`）、🔍 PubMed 収載、🔍 PubMed に見つからない |
| 検索から除くもの | WP・プレプリント・書籍 | 同じものに加え、レター・論説・コメント（`--include-preprints` で残す） |
| カードの欄 | RQ・X・Y・データ・識別戦略 | 臨床上の問い・対象集団・介入または曝露・アウトカム・研究デザイン・効果量 |
| レポート | 学説・手法 | 研究デザイン別のエビデンス・効果・安全性と有害事象 |
| 本文 | 5.2 のとおり | 同じものの後に、Europe PMC 経由の PMC の本文（ページの区切りなし） |

- `card --set` のキーは同じ: `rq`、`data`、`x`、`y`、`method`、`findings`、`limits`、`memo`。
- `add` と `fix --id` は `PMID:<番号>` と PubMed の URL も受け付ける。DOI はまず PubMed で引く。
- ✅ MEDLINE はその論文の PubMed での状態で、索引される雑誌でもごく新しい論文は 🔍 PubMed 収載になることがある。雑誌については `./priorwork journal "<誌名か ISSN>" --medline` が NLM Catalog に聞く。
- 撤回（PubMed・OpenAlex）は ⚠️ と `check` の ERROR になり、`fix --confirm` では消えない。`--offline` でない `check` は後からの撤回も見つける。
- 検索の記録には、各検索語を PubMed がどう解釈したかと全体の件数が残る。
- レポートには、叙述的レビューであり、システマティックレビューでも診療指針でもないと書かれる。

### 2.5 サーベイごとの専用のフォルダ

```bash
./priorwork new "<topic>" --slug <slug> --by "<model>"          # worktrees/<slug>/ に（既定）
./priorwork new "<topic>" --slug <slug> --by "<model>" --here   # このフォルダの今のブランチに
./priorwork worktree                       # worktree の一覧と、未コミット・未 push のもの
./priorwork worktree --remove <slug>       # ブランチは残る
```

- `new` は、今のフォルダとブランチに触らずに、main の先頭（リモートがあれば、取ってきたリモートのもの）から `worktrees/<slug>/` を、サーベイの名前の新しいブランチで作る。そのサーベイのコマンドはそのフォルダで実行する。Git が無いか、まだコミットが無ければ、このフォルダに作ってそう知らせる（`--worktree` を付けると、そうせずに止まる）。`--here` を付けると、このフォルダに作る。
- その中の `.env`・`.venv`・`.priorwork/data`・`.priorwork/cache` は本体へのリンクで、キー・雑誌のリスト・エンジン・取得した本文を共有する。更新はすべてに及ぶ。リンクと `worktrees/` は、コミットを増やさず、`git` の `info/exclude` で Git から除く。
- `status` が一覧し、それらのブランチを「ほかのブランチ」から外す。
- `--remove` は、未コミットの変更や未 push のコミットがあれば断る。`--force` を付けると、それらは失われる。

### 2.6 ほかの分野のサーベイ

`./priorwork new "<テーマ>" --slug <slug> --discipline general` で、自然科学・工学などのサーベイを、`--discipline cs` で情報科学・AI のサーベイを作る。後からは変えられない。

| | `general` | `cs` |
| :--- | :--- | :--- |
| 検索で残す分野 | すべて | 情報科学・数学・工学（`--search-field cs`） |
| プレプリント | 除く（`--include-preprints` で残す） | 📝 プレプリントとして残す |
| カードのキー | `rq`（問い）、`data`（対象・データ）、`method`（方法）、`findings`、`limits`、`memo` | `rq`（課題）、`method`（手法）、`data`（データ・ベンチマーク）、`x`（比較対象）、`findings`、`limits`、`code`（コードの公開先）、`memo` |
| レポート | 主な研究の流れ、方法とデータ | 主なアプローチ、ベンチマークと評価 |

どちらでも:

- 検索は Semantic Scholar。書籍と掲載先の分からない論文は除き、`--include-preprints` で残す。
- **雑誌:** 収録リストで判定しない。📄 学術誌の論文・🎤 学会論文・📕 書籍や書籍の章・❌ プレプリントの別だけを示す。学術誌と学会は同じ順位なので、結果は被引用数で並ぶ。`--ssci-only` は断る。
- DOI の無い論文が arXiv にあれば、arXiv の DOI を付ける。DOI を付けない学会（ICLR など）で発表されたと Semantic Scholar にある論文は学会論文とし、DOI は arXiv 版のものだという ℹ️ を付ける。OpenAlex にまだ無い arXiv の DOI は警告しない。
- `check` は、採用したプレプリントを INFO で挙げる。
- 人文学は収録が薄い。書籍や英語以外の文献はデータベースに無いことが多い。

---

## 3. 文献を探す

### 3.1 検索

```bash
./priorwork search "<English query>" --into SURVEY
./priorwork search "minimum wage + employment -teen" --into SURVEY --bulk --sort citations
./priorwork search "<query>" --into SURVEY --year 2010-2024 --journal "American Economic Review" --ssci-only
```

- 既定は Semantic Scholar の関連度検索。`--bulk`: `+`（かつ）、`|`（または）、`-`（除く）、`"句"`、被引用の多い順（`AND`・`OR`・`NOT` はこれに直す）。
- `--sort citations|relevance|recent|cpy`、`--year`、`--journal`（正式名か ISSN。繰り返せる）、`--ssci-only`（`--indexed-only` とも書ける。医学のサーベイでは MEDLINE と SCIE）、`--field social|medical|cs|all`、`--source auto|pubmed|s2`、`--limit N`（full のサーベイに入れるときは既定 25、ほかは 10）、`--include-preprints`（本・ワーキングペーパー・プレプリント・掲載先不明は既定で除く）。
- DOI・掲載誌・ISSN は OpenAlex で照合する。ワーキングペーパーと掲載版が両方見つかれば、掲載版だけを残す。
- `--journal` を付けると、Semantic Scholar（`venue` で絞る）**と** OpenAlex（誌名か ISSN から引いた誌の source ID で絞る）の両方で探す。Semantic Scholar は誌名（venue）を持たない論文が多く、venue での絞り込みから黙って落ちる。OpenAlex の結果のうち Semantic Scholar に無かったものを足し（DOI で重複を除く。`--bulk` なら被引用数で並べ直し、それ以外は Semantic Scholar の順を保って、足した論文を OpenAlex での順位の位置に差し込む）、足した件数をお知らせに出す。`--journal` のときは SSCI 判定で並べ直さない（誌が同じなので）。どちらで見つかったかは各レコードの `found_in` に（一覧では「見つけた所: S2 / OpenAlex / S2 + OpenAlex」）、検索ログには `openalex`（`used` / `failed`）と `openalex_added` が残る。OpenAlex が失敗したら、お知らせを出して Semantic Scholar の結果だけを返す。`--journal` が無ければ OpenAlex では検索しない（キーワード検索の精度が低い）。
- 雑誌の論文なのに DOI がプレプリント・WP のもの（OSF・SocArXiv・SSRN・arXiv・NBER など）か OpenAlex の知らないものは、題名で OpenAlex を引く（誌の source ID か ISSN も添える）。雑誌版が一致すれば（`same_title`、年の差 ±2 以内）その DOI と書誌情報に替え、元の DOI を `preprint_doi` に残し、注記（ℹ️、`notes`）を付ける。一致しなければ警告のまま。1 回の検索で 10 件まで引く。

### 3.2 引用をたどる

```bash
./priorwork snowball SURVEY --direction both --min-links 2
```

採用論文の参考文献と被引用を OpenAlex から集め、つながる採用論文の多い順に並べる。採用論文が3本以上なら、既定では2本以上とつながるものだけを取る。

### 3.3 1本の論文

```bash
./priorwork add SURVEY 10.1257/aer.91.5.1369             # 登録して採用
./priorwork add SURVEY 10.1257/aer.91.5.1369 --candidate # 候補として登録
./priorwork get 10.1257/aer.91.5.1369
./priorwork citations 10.1257/aer.91.5.1369 --sort cited
./priorwork references 10.1257/aer.91.5.1369
./priorwork journal "Journal of Public Administration Research and Theory"
./priorwork fix SURVEY 12 --id 10.1093/jopart/xyz --authors "A; B" --year 2019
./priorwork fix SURVEY 12 --journal "Labour Economics" --pages 101-122
./priorwork fix SURVEY 12 --confirm "checked the publisher's page"
./priorwork fix SURVEY --issue-years [--dry-run]            # 採用論文の年をすべて掲載号の年に
```

`fix` は、ワーキングペーパーの DOI を掲載版のものに替え、著者・年・題・誌名・ページを直し、確かめた警告を（何を確かめたかとともに）解除する。掲載された論文にデータベースが WP のシリーズ（SSRN）を誌名として返したときは誌名を、1 ページだけの範囲（`145-145`）を返したときはページを直す。`--id` で別の DOI が返ってきたら、データベースが 2 つの版を 1 本として持っている。`fix` はそれを知らせる。

年は、オンラインで先に公開された年ではなく掲載号の年で引く。`add` と `include` は、巻のある論文の年を掲載号の年に直す（元の年は `online_year` に残る）。`check` はまだ食い違う採用論文を知らせ、`fix SURVEY --issue-years` がそれをまとめて直す（1 本ずつの `fix --year` と同じ。`--dry-run` で先に一覧を見る）。DOI の題が副題だけ違うものは ERROR でなく INFO、OpenAlex が DOI を知らないものは WARN にする（`priorwork get <DOI>` で確かめてから `fix --confirm`）。

2 語以上の姓は `"Audinet de Pieuchon, Nicolas"` の形で渡すと、姓の全体が残る。

原典と突き合わせて誤りと分かった論文の WARN（本文のテキストが取りこぼした表にあるカードの数値など）は、`fix SURVEY N --confirm-warning "<WARN の文言の一部。数値など>" --reason "<確かめたこと>"` で記録する。以後の `check` は、#N についての WARN のうちその文言を含むものを出さず、外した件数を知らせる。`--reason ""` で記録を消す。ERROR はこの方法では外せない。

直しはワークスペースの中で共有される: 論文を登録するとき（`add`・`search`・`snowball`）、ほかのサーベイがその論文を `fix` で直していれば（書誌の欄・`--confirm`・`--confirm-warning`）、その直しを引き継ぎ、どのサーベイからかを注記（ℹ️）する。ほかのサーベイが掲載版の DOI に替えた論文なら、同じことをする `fix --id` を注記する。

---

## 4. 選別

```bash
./priorwork include SURVEY 2 5 7 --reason "..."
./priorwork exclude SURVEY 3 --reason "theory only"
./priorwork maybe SURVEY 9 --reason "..."
./priorwork reset SURVEY 9
```

警告のある論文は、採用する前に確かめる:

| 警告 | 意味 | すること |
| :--- | :--- | :--- |
| DOI が別のタイトルを指している | Semantic Scholar の DOI が別の論文のもの | 正しい DOI を探し `fix --id` |
| DOI がワーキングペーパー・プレプリント版 | 掲載誌があるのに DOI が SSRN などの版 | 掲載版の DOI に `fix --id` |
| OpenAlex が DOI を知らない／DOI 無し／未確認 | 誤り・欠け・確かめられない | 確かめて `fix` |
| 書評・コメントかもしれない | 「…, by 著者」のような題、1ページだけ | たいてい除外 |

🟡（推定）の雑誌を「SSCI 収録」と言わない。リストで確かめたのは ✅ だけだ。

---

## 5. 論文カード

### 5.1 欄

```
### #1 Acemoglu et al. (2001): The Colonial Origins of Comparative Development
- Source: American Economic Review 91(5) | ✅ SSCI | cited by 8534 | DOI   ← automatic
- Evidence: unchecked / abstract only / full text checked
- RQ: Do institutions cause the differences in income between countries?
- X (explanatory variable / treatment): the quality of today's institutions
- Y (outcome): GDP per capita in 1995
- Data / sample: 64 former colonies
- Identification: 2SLS, with settler mortality as the instrument
- Main findings: better institutions raise income substantially
- Limitations: measurement error in the mortality data
- Notes:
```

```bash
./priorwork card SURVEY 3
./priorwork card SURVEY 3 --set evidence=fulltext rq="..." findings="..."
```

- キー: `evidence`（`unchecked`・`abstract`・`fulltext`）、`rq`、`x`、`y`、`data`、`method`、`findings`、`limits`、`memo`（ほかの種類のサーベイでは名前が変わり、無い欄もある: [2.4](#24-医学のサーベイ)、[2.6](#26-ほかの分野のサーベイ)）、原稿から始めたサーベイでは `role`（原稿での役割）。値の中の改行は、欄の下の箇条書きになる。
- 欄の**1行目**は比較マトリクスに入るので、短い1文にする。
- 要旨か本文に書かれていることだけ。無ければ「記載なし」。レポートの言語で書き、用語は原語を括弧で添える。
- `fulltext` では、データ・識別・主な結果にページ（`(p. 12)`）を付ける。本文に改ページが無いときは「(ページ未確認)」。
- 採用を取り消した論文のカードは状態ファイルに残り、採用し直すと戻る。

### 5.2 本文

```bash
./priorwork fulltext SURVEY 3
./priorwork fulltext SURVEY 3 --pdf path/to/paper.pdf
./priorwork fulltext SURVEY 3 --outline            # 見出しと表・図の見出し（ページ付き）
./priorwork fulltext SURVEY 3 --pages 5-9          # このページだけ
./priorwork fulltext SURVEY 3 --grep "N =|Table 3" # この語（正規表現）のある行（ページ付き）
./priorwork fulltext SURVEY 3 --references         # 別に分けた参照文献の節
./priorwork fulltext SURVEY --all                  # 本文の無い採用論文すべて
```

探す順: ローカルの Zotero の PDF（DOI で照合）、Zotero のウェブ API で見つかる PDF（WebDAV か Zotero のファイル同期。サーベイのコレクションが先）、Zotero が索引した本文（ページ無し）、オープンアクセスの PDF（OpenAlex の知るすべての所在と、ランディングページの `citation_pdf_url`）。残すのは取り出した文章だけで、`.priorwork/cache/fulltext/` に置く。取れなかったことも記録する。

- **`--all`** は、本文の無い採用論文の本文を順に取り、前に見つからなかったものも取り直す（その後でユーザーが PDF を Zotero に足していることがある）。1 本ごとに保存するので、途中で止まっても取った分は残る。
- **カードを並列で書く。** `status SURVEY --json` の `"cards": {"workers", "model", "batch"}`（`PRIORWORK_CARD_WORKERS` は 1〜4、既定 1。`PRIORWORK_CARD_MODEL` は `same` か `sonnet`。ワークスペースの `.env` に置き、設定のページでは「カードの記入」）。2 以上なら、スキル `priorwork-extract` が `--all` で本文を取り、最大 `workers` 個のサブエージェントに `batch`（5）本ずつ渡す。サブエージェントは読むだけでカードの値を返し、元のエージェントが組ごとに `card --set` で書く。サーベイを書き換える命令はそのサーベイに鍵を掛けるので、書き込みどうしは互いを待つ。
- **ファイル全体でなく、部分ごとに読む**（論文 1 本でおよそ 2 万トークン）。参照文献の節は別に分ける（`<ファイル>.refs.txt`）。その後ろの付録は残す。`--outline`・`--pages`・`--grep` は保存した本文を読み、取り直さない。これより前に保存した本文も、こうして読むときに分ける。
- **印刷されたページ番号。** PDF の各ページに続き番号が印刷されていれば、出力と `--outline` が、PDF のページと印刷されたページの対応を示す。掲載版なら印刷された番号で書く。
- **ほかのサーベイの本文を使う。** ワークスペースのほかのサーベイに同じ論文の本文（欠けておらず WP 版でないもの）があれば、`fulltext` はそれを使う。`--refresh` で取り直す。
- **PDF の読み取り。** Docling を入れると（`pip install "priorwork[docling]"`。PyTorch ごと入るので 1〜2 GB）、手元のレイアウトのモデルが PDF を Markdown にする: 表は表のまま、見出しに印が付き、ページのヘッダー・フッターは除かれる。CPU で 1 ページ 2〜3 秒ほどかかり、API キーは要らない。ページの区切りは pypdf と同じく `=== page N ===`。`PRIORWORK_PDF_ENGINE=pypdf|docling` で固定できる（既定は `auto`）。Docling で読めない PDF は pypdf で読む。どちらを使うかは `doctor` に出る。
- **文字コードの並び。** 古い PDF には、文字がコード（`/C67/C111/C114…`）で取れるものがある。本文を保存するときに文字へ戻す（単語の間の空白は無いことがある）。0.2.8 より前に保存した本文は `--refresh` で取り直す。
- **スキャンした PDF（ページの画像だけ）は、Refolio で文字認識（OCR）して読む。** Refolio はファミリーの PDF の道具（`pip install "priorwork[ocr]"` で `refolio>=0.1.6` が入る）。`fulltext` は `refolio text --json` を動かし、ページごとに、文字層があればそれを、無ければ NDLOCR-Lite（手元の文字認識。日本語や古い印刷物に強い。`refolio setup --ocr` で入れる。約 0.5 GB）で、それも無ければ手元の視覚モデルで読む。Refolio が無ければ、入れ方を示す。情報には `"ocr": "refolio"` と出て、出力は文字や数字の読み違いがありうると知らせる。数字は PDF のページで確かめる。`ZOTERO_WRITE=1` で論文が Zotero にあれば、その本文を `<PDF の名前>_ocr.md` としてアイテムに添付し（タグ `priorwork:ocr`。メモには何で読んだかを書く）、サーベイの Zotero への書き込みとして記録する（`zotero --undo` でごみ箱へ）。次からは、どのマシンでも、`fulltext` がその添付を読み（`"ocr": "zotero"`）、文字認識し直さない。WebDAV のときは、WebDAV のアカウントが共有にファイルを作れることが要る（Nextcloud なら、共有に「作成」と「編集」の権限を付ける）。書き込めなければ何も足さず、本文は手元のキャッシュにだけ残る。足せなかったことは結果（`"zotero_attachment_error"`）にも残し、出力の最後に示す。
- **`--ocr` で文字認識を強制する。** 文字の層があっても化けている PDF（出版社の古い OCR、日本語の文字コードの崩れ）では、Refolio がページの画像を読み、層も前の `_ocr.md` も使わない。`--ocr`（`--ocr ndlocr`）は NDLOCR-Lite、`--ocr ai` は手元の AI。1 本に数分かかるので、本文が読めないときだけ使う。`check` は、保存した本文が文字認識していない画像だけの採用論文を挙げる（0.2.5 より前に取ったもので、見逃しがあった）。`--refresh` で取り直す。
- **手元の視覚モデル。** このマシンの設定（下）の `AI_URL`（OpenAI 互換のサーバー。Ollama・LM Studio・llama.cpp の server・vLLM など。例: `http://localhost:11434/v1`）と `AI_MODEL`（視覚モデル）。Octavo・Refolio と同じもの。Priorwork はこれを Refolio に渡す（`--ai-url`・`--ai-model`、`AI_ALLOW` からは `--ai-allow`。localhost のほかに手元とみなすホスト）。Refolio はそうした手元のホストにしかページを送らない。API キーは送らず、読まない。`AI_TIMEOUT` は 1 ページを待つ秒数（既定 600）。`doctor` はスキャンした PDF を何で読むかを示し、接続の確認ではサーバーにモデルの一覧を問い合わせる（`GET <url>/models`）。

---

## 6. 書く・検査する・書き出す

### 6.1 レポート

まとめが先に来る: 背景（1）、理論の系譜・手法・合意と論争・空白（2〜5。主張ごとに採用論文を引く）、利用者の研究への仮説と含意（6。先行研究とは分ける）。そのあとに比較マトリクス・カード・参考文献（自動）。Mermaid の図（```` ```mermaid ````）は HTML で描かれる。

```bash
./priorwork section SURVEY                     # 章の一覧
./priorwork section SURVEY 2                   # 2 章の文章（見出しの一部でもよい）
./priorwork section SURVEY 2 --file text.md    # 文章を差し替える（- なら標準入力から）
./priorwork render SURVEY                      # 管理ブロックを作り直す
```

`section --file` は、見出しとその下のコメント（書く内容・まとめの節の印）を残し、ほかを差し替える。文章は章の見出しを除いて渡し、中の見出しは `###` にする。priorwork が作り直す章（範囲・マトリクス・カード・参照文献・記録）には書けない。

### 6.2 検査

```bash
./priorwork check SURVEY
./priorwork check SURVEY --offline
```

| 検査 | レベル |
| :--- | :--- |
| 文章とカードの「著者 (年)」が登録済みの論文に対応しているか | ERROR（未登録）/ WARN（未採用） |
| 2001a / 2001b が参考文献と合っているか | WARN |
| 文章中の DOI が登録済みか | ERROR |
| 採用論文の ⚠️、OpenAlex での DOI とタイトルの一致 | ERROR |
| カードの確認レベル、未記入の欄 | WARN |
| `fulltext` のカード: 本文に無い数値、論文に無いページ、ページ無し、本文未取得 | WARN |
| PDF に印刷されたページ番号が登録のページと合わない | WARN |
| レポートの言語で書かれていないカード | WARN |
| 論文を引いていないまとめの節、食い違う採用数 | WARN |
| Zotero に無い採用論文 | WARN |
| レポートが状態ファイルと一致しているか | WARN |
| 未選別の候補、SSCI 以外の採用論文、組織名・図表番号とみなした引用 | INFO |

数は書き方が違っても同じとみなす: 1300万 と 13 million、10月 と October、30 と thirty。`cs` の要旨だけのカードでは、`code` が空でも知らせない。Octavo のプロジェクトの `.bib` に無い論文は、サーベイではなく Octavo の側で直すもので、WARN にもそう出る。

引用でないものは、レポートに書いて外せる:

```markdown
<!-- priorwork:ignore-citation Smith (2015) -->
```

### 6.3 別のモデルによる監査

```bash
./priorwork audit SURVEY --by "<model>" --note "..."
./priorwork audit SURVEY
```

利用者に頼まれたときだけ行う。すべてのカードを本文と比べ、引用の向き、先行研究と称した仮説、除外した論文を確かめ、直して、監査を記録する。サーベイを書いたモデルは断られる。

### 6.4 書き出し

```bash
./priorwork export SURVEY                       # reports/<name>.html
./priorwork export SURVEY --format docx         # または md
./priorwork export SURVEY --with-abstracts
./priorwork derive SURVEY handout --purpose "lecture handout" --length 2000 --structure "a; b; c"
./priorwork export SURVEY --derived handout
```

カードが未確認か未記入、または検査に ERROR があるあいだは「下書き」と付く。`derive` はサーベイから作る短い文章（`reports/<name>.<文章名>.md`）を記録する。引くのは本文で確かめた採用論文だけで、分量には括弧の中の引用を数えない（`--count-citations` で数える）。

---

## 7. 原稿から始める

```bash
./priorwork read manuscripts/make_or_buy
./priorwork new "<topic>" --slug <slug> --manuscript manuscripts/make_or_buy
./priorwork add SURVEY --cited
./priorwork export SURVEY --draft
```

- `read` は Markdown・Quarto（.qmd とその HTML）・LaTeX・Word・PDF を文章にし、利用者の印（`[cite]`・`[@?]`・`TODO(priorwork): …`）を並べる。
- 1 本の原稿に、サーベイとレポートは 1 本。欠けの地図、文献で支える主張（食い違う知見も）、足すもの（前後の文を引いた「**場所**」と「**理由**」付き。節をまるごとでもよい）、引用の向きの点検、足りない先行研究、仮説と文献、論の組み立て、まず直すところ。頼まれていない節は「対象外」と書く。
- `export --draft` は足すものを参考文献つきで書き出す。`export --octavo` は残りを「著者へ」の部分として足す。
- 前の版で `--purpose draft`・`advice` で作ったサーベイは、そのレポートのまま続けられる。
- カードには「**原稿での役割**」（`role`）が付く。原稿そのものは書き換えない。
- `add --cited` は、原稿が引いている論文（その `.bib` の DOI）を登録する。

---

## 8. Zotero

```bash
./priorwork zotero                          # 結び付きの確認
./priorwork zotero --collections            # コレクションの木
./priorwork zotero SURVEY --collection "Parent / Child"   # 結び付ける（"" で外す）
./priorwork zotero SURVEY --import          # コレクションの論文を候補に登録
./priorwork zotero SURVEY --dois            # Zotero に無い採用論文の DOI（魔法の杖用）
./priorwork zotero SURVEY --add --dry-run   # --add が入れるもの
./priorwork zotero SURVEY --add
./priorwork zotero SURVEY --add --also "論文 / 参考文献"   # 別のコレクションにも（Octavo のプロジェクトのものなど）
./priorwork zotero SURVEY --undo
./priorwork zotero --tidy-keys --dry-run    # 重複の統合で末尾に文字が残った引用キー
./priorwork zotero --tidy-keys              # その文字を外す（--undo で戻す）
```

- 設定（[10.1](#101-このマシンの設定とワークスペースの設定)）: `ZOTERO_API_KEY`、`ZOTERO_USER_ID`、`ZOTERO_DATA_DIR`（ローカルの Zotero）、`ZOTERO_WEBDAV_URL` / `_USER` / `_PASSWORD`（WebDAV のファイル同期）は Octavo と共有。`ZOTERO_WRITE` はワークスペースの `.env` に。
- 既定では読むだけだ。`--add` には `ZOTERO_WRITE=1` と書き込める鍵が要る。ライブラリにある項目（同じ DOI か題）はコレクションに加え、無ければ新しく作る。項目を変えたり消したりせず、ほかのコレクションに触れず、コレクションも作らない。ほかに書くのは、スキャンした PDF の文字認識の本文を `fulltext` が添付すること（5 節）と、ユーザーが頼んだときに `--tidy-keys` が引用キーを書き換えることだけ。`--undo` は Priorwork が書いたものだけを戻す。標準の進め方ではカードの前の停止で一覧を示し、利用者が同意してから入れる。全自動では止まらずに入れ、手動では毎回尋ねる。
- 結び付けると、「Zotero にある」はそのコレクション（とその下）にあることで、本文もまずその PDF から取る。
- ライブラリは zotero.org から読み、`.priorwork/cache/zotero/` に置く（変わった分だけ読む。`--refresh` で全部）。そこで PDF の無い論文は、`fulltext` がその論文の添付だけを Zotero に聞き直す。同じ論文がライブラリに2件あれば PDF のある方を使い、両方のキーをお知らせに出す。Zotero の「重複アイテム」で統合するようユーザーに頼む。
- **統合の後の引用キー。** 書誌だけで作ったアイテム（Priorwork が作るものなど）には `smith2009` が付き、同じ論文を Zotero Connector で取り込み直すと `smith2009a` が付き、統合するとそちらが残る。`--tidy-keys` は、文字の無いキーをごみ箱の外のどのアイテムも使っていなければ、末尾の文字を外す（`smith2009a` と `smith2009b` があれば前の方だけ）。ユーザーが頼んだときだけ、まず `--dry-run` で示してから実行する。`ZOTERO_WRITE=1` が要る。その間に Zotero で変わったキーには触らない。書き換えは `.priorwork/zotero-keys.json` に順に記録する（アイテムごとの古いキーと新しいキー。`--undo` は逆向きの組を `"undo": true` を付けて足す。コミットする）。古いキーで引用している原稿は、そちらも直す必要がある（Octavo で直すなど）。`--tidy-keys --undo` で元に戻す。

---

## 9. Octavo

```bash
./priorwork scope SURVEY --octavo ../make_or_buy
./priorwork export SURVEY --octavo
./priorwork export SURVEY --octavo ../make_or_buy --bib literature/literature.bib
./priorwork requests
./priorwork requests <id> --done --survey SURVEY
./priorwork requests <id> --decline --note "..."
```

- Octavo の原稿はそのプロジェクトに置いたまま、その場で読む。1つのサーベイが複数のプロジェクトに、1つのプロジェクトが複数のサーベイに使える。
- `export --octavo` はプロジェクトの `literature/priorwork/` に書く: `<survey>.md`（プロジェクトの `.bib` のキーで `[@key]`）、`<survey>.json`（目録。`draft`・`synthesis`・`complete`）、`<survey>.cards.json`（カード）。プロジェクトのほかの所には書かない。
- `.bib` に無い論文は `[@PRIORWORK:<DOI>]` と書く。利用者が Zotero に入れ、Octavo のプロジェクトで `octavo bib pull` と `octavo priorwork resolve` を実行する。
- サーベイを Octavo のプロジェクトのコレクション（`zotero_collection`）の下のコレクションに結び付ければ、`octavo bib pull` がすべてのサーベイの採用論文を集める。
- Octavo からの依頼は `.priorwork/requests/<id>.json` に届く。結果を記録する。
- **Octavo のプロジェクトを移した・分けたとき**（1つのプロジェクトが2つになったなど）: 新しいプロジェクトをそれぞれ結び付けて古いものを外し、新しいプロジェクトのそれぞれに書き出す。古いプロジェクトの `literature/priorwork/` は動かしも消しもしないので、残っていることを利用者に伝える。

  ```bash
  ./priorwork scope SURVEY --octavo ../reorg --octavo ../hiring --unlink-octavo ../two_shocks
  ./priorwork export SURVEY --octavo ../reorg
  ./priorwork export SURVEY --octavo ../hiring
  ```

  結び付けたプロジェクトは `status SURVEY` に出る。プロジェクトが無くなったリンクは `check` が WARN で知らせる。古いプロジェクトの原稿から始めたサーベイなら、`scope SURVEY --manuscript <パス>` で新しい原稿を指す。Octavo のプロジェクトが `.bib` を別々の Zotero のコレクションから取るなら、採用論文をもう一方にも入れる（`zotero SURVEY --add --also "<コレクション>"`）。新しいプロジェクトに要るのにどのサーベイも扱っていないテーマは、古いサーベイの範囲を広げずに新しいサーベイにする（`priorwork new` の後に `scope --octavo <パス>`）。

---

## 10. 設定とエンジン

```bash
./priorwork settings                         # 設定（キーの値は出さない）
./priorwork settings --stdin                 # 標準入力の KEY=VALUE の行で設定する
./priorwork settings --move-to-machine       # .env のキーを、このマシンの設定に移す
./priorwork settings --import-ssci SSCI.csv  # Clarivate の Master Journal List の SSCI リスト
./priorwork doctor --online
./priorwork sync                             # AGENTS.md とスキルをエンジンの版に（--diff、--force）
./priorwork upgrade                          # 最新のエンジンにして sync（--to X.Y.Z）
```

| 設定 | 用途 |
| :--- | :--- |
| `SEMANTIC_SCHOLAR_API_KEY` | 推奨。無いと検索が HTTP 429 になりやすい |
| `OPENALEX_API_KEY`、`OPENALEX_MAILTO` | 任意 |
| `NCBI_API_KEY` | 任意。PubMed はこれがあれば毎秒 10 件、なければ 3 件まで |
| `ZOTERO_*` | [8](#8-zotero) |
| `AI_URL`、`AI_MODEL`、`AI_TIMEOUT`、`AI_ALLOW` | スキャンした PDF を読む手元の視覚モデル（[5.2](#52-本文)） |

SSCI の表示: ✅ リストで確認、🟡 約 100 誌の組み込みのリストから推定（要確認）、🔍 不明、⚪ リストに無い。📕 本・❌ ワーキングペーパーとプレプリント・❓ 掲載先不明は、既定で検索結果から除く。

### 10.1 このマシンの設定と、ワークスペースの設定

- **このマシンの設定ファイル** `~/.config/refolio/env`（どの OS でも。Linux で `XDG_CONFIG_HOME` があれば `$XDG_CONFIG_HOME/refolio/env`。`REFOLIO_CONFIG` で別の場所を指せる）は、Priorwork・Octavo・Refolio が共有する。API キー・Zotero・手元の AI・雑誌リストの場所を、どのワークスペースにも一度で設定する。`.env` と同じ形（`KEY=value`。`#` がコメントになるのは行頭だけ）。本人だけが読めるようにする（権限 600）。ほかの人も読めれば Priorwork が警告し、作るときは 600 で作る。Priorwork が読む AI の鍵は、ここにも無い。
- **ワークスペースの `.env`** はそれより優先され、そのワークスペースだけで変えたいものと、`ZOTERO_WRITE`（サーベイごとに決めるもの）と `PRIORWORK_CARD_WORKERS`・`PRIORWORK_CARD_MODEL`（5.2）を置く。プロセスの環境変数は、その両方より優先される。そこでの手元の AI の名前は `PRIORWORK_AI_URL`・`PRIORWORK_AI_MODEL`・`PRIORWORK_AI_TIMEOUT`・`PRIORWORK_AI_ALLOW`。接頭辞の無い `AI_URL` の環境変数は読まない。
- `settings`（と設定ページ）は、いま効いている側に書く: `.env` にそのキーの値があれば `.env` に、無ければこのマシンの設定に。`settings --move-to-machine` は `.env` のキーをこのマシンの設定に移す（そこに別の値があるキーは移さず、名前を示す）。`doctor` は、ファイルと、そこから使っているキーと、`.env` が上書きしているキーを示す。

### 10.2 再試行・キャッシュ・表示の言語

- 再試行: HTTP 429・5xx・通信エラーは 5・10・20・40・60 秒待って、最大 5 回（`PRIORWORK_MAX_RETRIES`）。
- キャッシュ: API の応答を `~/.cache/priorwork/` に 7 日保存する（`PRIORWORK_CACHE_TTL_DAYS`。`PRIORWORK_NO_CACHE=1` か `--no-cache` で使わない）。
- 表示の言語: `PRIORWORK_LANG=ja|en`。無ければロケール。

---

## 11. コマンド

```bash
./priorwork init [DIR] [--lang en|ja]
./priorwork settings [--stdin] [--import-ssci CSV]
./priorwork doctor [--online]
./priorwork sync [--force|--diff]
./priorwork upgrade [--to X.Y.Z]
./priorwork worktree [--remove NAME [--force]]
./priorwork status [SURVEY] [--archived]
./priorwork new "<topic>" --slug <slug> --by "<model>" [--mode standard|auto|manual] [--depth quick|full] [--manuscript PATH] [--question ... --years ... --fields ... --inclusion ... --exclusion ...]
./priorwork scope SURVEY [--question ...] [--mode ...] [--go-on] [--depth ...] [--search-field social|medical|cs|all] [--manuscript PATH] [--octavo PATH] [--unlink-octavo PATH] [--languages "..."] [--by "<model>"]
./priorwork archive SURVEY [--undo]
./priorwork read PATH [--out FILE]
./priorwork requests [ID] [--done --survey SURVEY | --decline --note "..."]
./priorwork search "<query>" [--into SURVEY] [--bulk] [--sort citations|relevance|recent|cpy] [--year 2010-2024] [--journal "<name>" ...] [--ssci-only] [--field social|medical|cs|all] [--limit N]
./priorwork snowball SURVEY [--direction both|references|citations] [--limit N] [--min-links N]
./priorwork list SURVEY [--status candidate maybe included excluded] [--abstract]
./priorwork include|exclude|maybe SURVEY N... --reason "..."
./priorwork reset SURVEY N...
./priorwork add SURVEY <DOI>... [--candidate] | --cited
./priorwork fix SURVEY N [--id <DOI>] [--authors "A; B"] [--year Y] [--title T] [--journal J] [--pages P] [--confirm "..."]
./priorwork fix SURVEY [N] --issue-years [--dry-run]
./priorwork fix SURVEY N --confirm-warning TEXT --reason "..."
./priorwork card SURVEY N [--set KEY=VALUE ...]
./priorwork section SURVEY [N [--file PATH]]
./priorwork fulltext SURVEY --all [--refresh]
./priorwork fulltext SURVEY N [--pdf PATH] [--refresh] [--ocr [ndlocr|ai]] | --outline | --pages N-M | --grep WORDS [--context N] | --references
./priorwork render SURVEY
./priorwork check SURVEY [--offline]
./priorwork audit SURVEY [--by "<model>" --note "..."]
./priorwork export SURVEY [--format html|docx|md] [--with-abstracts] [--draft] [--derived NAME] [--octavo [PROJECT] [--bib PATH]]
./priorwork derive SURVEY [NAME --purpose "..." --length N --structure "a; b; c" [--count-citations]]
./priorwork zotero [SURVEY] [--collections] [--collection NAME] [--import] [--dois] [--add [--also COLLECTION] [--dry-run]] [--undo]
./priorwork zotero --tidy-keys [--dry-run] [--undo]
./priorwork get <DOI>
./priorwork citations <DOI> [--sort cited]
./priorwork references <DOI> [--sort cited]
./priorwork journal "<journal or ISSN>"
./priorwork docs [SECTION] [--search WORD] [--all] [--lang en|ja]
```

---

## 12. うまくいかないとき

- **HTTP 429（レート制限）**: `SEMANTIC_SCHOLAR_API_KEY` を設定する。Priorwork は5回まで待って試し直す。
- **論文が見つからない**: 国内の学術誌（J-STAGE など）の論文は、Semantic Scholar にも OpenAlex にも無いことが多く、対象外だ。
- **本文が取れない**: 出版社は自動のダウンロードを断る。Zotero に PDF を添付するよう利用者に頼むか、`fulltext --pdf` を使う。
- **スキルが古いようだ**: `./priorwork status` がそう言う。`./priorwork sync`。
- **「ブランチ … にあります」**: サーベイは別のブランチにある。`git switch` で移る。
- **何がおかしいかわからない**: `./priorwork doctor --online`。
