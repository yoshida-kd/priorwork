"""CLI が画面に出す文字列と、レポートに書く文言の日本語。

鍵は `i18n.t()` / `i18n.tl()` に渡す**英語の原文そのまま**。原文を直したら、ここの鍵も直すこと
（直し忘れは英語のまま出るだけで落ちない）。tests/test_i18n.py が、コードの中の `t('…')` / `tl(…, '…')` と
この表の過不足・差し込み口の名前を突き合わせる。

埋め込みは `{name}` の名前つき。順番は変えてよいが、**名前は原文と同じもの**を使うこと。
英語の単数・複数（`{n|paper|papers}`）は日本語では使わず、`{n}` と書く。

レポートの文言（見出し・記入欄の名前・確認レベル・採否の名前）は、
既存のレポートを再生成しても文言が変わらないように、ここを変えるときは注意する（記入欄の名前はレポートから読み返す）。
"""

MESSAGES = {
    # -- 採否・深さ・確認レベル（survey.py。CLI の表示とレポートの両方） --------------------
    "Candidate": "候補",
    "Included": "採用",
    "Excluded": "除外",
    "Maybe": "保留",
    "Quick (a narrow topic; get an overview fast)": "簡易（狭いテーマ・短時間で概観をつかむ）",
    "Full (a broad topic; aim for coverage)": "本格（広範なテーマ・網羅性を重視）",
    "social sciences only (papers with no field are kept)": "社会科学だけ（分野の付いていない論文は残す）",
    "all fields": "すべての分野",
    "Fields searched": "検索の分野",
    "the search field is one of {choices}: {field}": "検索の分野は {choices} のいずれかです: {field}",
    "Left out {n|# paper|# papers} in other journals (e.g. {example}). Give each journal's full name, as the journal writes it":
        "ほかの誌の論文 {n} 件を除きました（{example} など）。誌名は、誌が名乗る正式な名前で指定してください",
    "only papers in this journal (its full name or ISSN; repeat for several). "
    "Searched in both Semantic Scholar and OpenAlex":
        "この誌の論文だけ（正式な誌名か ISSN。複数なら繰り返す）。Semantic Scholar と OpenAlex の両方で探す",
    "Added {n|# paper|# papers} from OpenAlex that the S2 search missed (S2 often has no journal name for them)":
        "S2 の検索に出なかった {n} 件を OpenAlex から足しました（S2 は誌名を持たないことがよくあります）",
    "OpenAlex does not know the journal {names}, so it was searched in S2 only":
        "OpenAlex に誌 {names} が見つからないため、S2 だけで探しました",
    "{error} → only the S2 results (OpenAlex was not searched for the journals)":
        "{error} → S2 の結果だけを返します（OpenAlex では誌を探していません）",
    "Did not look for the journal version of {n|# more paper|# more papers} (at most {max} per search; the warnings stay)":
        "残り {n} 件は雑誌版を探していません（1 回の検索で {max} 件まで。警告はそのまま）",
    "{error} → the journal versions of preprint DOIs are not looked for":
        "{error} → プレプリントの DOI の雑誌版は探していません",
    "Replaced the preprint / working-paper DOI {old} with the journal version {doi}":
        "プレプリント・WP の DOI {old} を雑誌版 {doi} に替えました",
    "{error} → abstracts are not filled in from Crossref": "{error} → Crossref から要旨を補いません",
    "unchecked": "未確認",
    "abstract only": "要旨のみ",
    "full text checked": "本文確認済",

    # -- レポートのカード（survey.CARD_FIELDS。レポートから読み返すので変えない） ---------------
    "Evidence": "確認レベル",
    "RQ": "RQ",
    "X (explanatory variable / treatment)": "X（説明変数・介入）",
    "Y (outcome)": "Y（被説明変数・成果）",
    "Data / sample": "データ・サンプル",
    "Identification": "識別戦略",
    "Main findings": "主な結果",
    "Limitations": "限界",
    "Notes": "メモ",
    "Source": "書誌",
    "Role in the manuscript": "原稿での役割",
    "  new ... --worktree         make it in its own folder and branch, alongside other surveys":
        "  new ... --worktree         専用のフォルダとブランチに作る（ほかのサーベイと同時に進める）",
    "  worktree [--remove NAME]   list the surveys' worktrees, or remove one":
        "  worktree [--remove NAME]   サーベイの worktree を一覧する、または消す",
    "It is in the worktree {path}: run this there": "worktree {path} にあります。そこで実行してください",
    "git is not available: {error}": "git を使えません: {error}",
    "This workspace is not a Git repository, so it cannot have worktrees": "このワークスペースは Git のリポジトリではないので、worktree を作れません",
    "There is no main branch to start the survey from": "サーベイの元にする main ブランチがありません",
    "{path} already exists. Continue there, or choose another slug": "{path} はすでにあります。そこで続けるか、別の slug にしてください",
    "Could not create the worktree: {error}": "worktree を作れませんでした: {error}",
    "Could not create the branch {name}: {error}": "ブランチ {name} を作れませんでした: {error}",
    "No worktree named {name}. See `priorwork worktree`": "{name} という worktree はありません。`priorwork worktree` で確かめてください",
    "You are inside this worktree. Run this from the workspace's main folder ({path})": "この worktree の中にいます。ワークスペースの本体のフォルダ（{path}）で実行してください",
    "{name} has {changes|# uncommitted change|# uncommitted changes} and {unpushed|# commit|# commits} not pushed. Commit and push first (--force throws them away)":
        "{name} には未コミットの変更が {changes} 件、push していないコミットが {unpushed} 件あります。先にコミットして push してください（--force を付けると失われます）",
    "Could not remove the worktree: {error}": "worktree を消せませんでした: {error}",
    "Worktree: {path} (branch {branch}). Work there from now on: open that folder, or `cd` to it. The workspace's keys, journal lists, Python and cache are shared with it":
        "worktree: {path}（ブランチ {branch}）。以後はそこで作業してください（そのフォルダを開くか、`cd` する）。ワークスペースのキー・雑誌のリスト・Python・キャッシュは共有されます",
    "Not in the workspace, so not shared: {names}": "ワークスペースに無いので共有していません: {names}",
    "Removed the worktree {path}. The branch {branch} stays": "worktree {path} を消しました。ブランチ {branch} は残っています",
    "No worktrees. `priorwork new ... --worktree` starts a survey in one": "worktree はありません。`priorwork new ... --worktree` で、worktree でサーベイを始められます",
    "{changes|# uncommitted change|# uncommitted changes}, {unpushed|# commit|# commits} not pushed": "未コミットの変更 {changes} 件、未 push のコミット {unpushed} 件",
    "In a worktree: {branch} ({path}). Work on it there": "worktree にあるサーベイ: {branch}（{path}）。そこで作業してください",
    "list the surveys' worktrees, or remove one (--remove)": "サーベイの worktree を一覧する、または消す（--remove）",
    "remove this worktree; its branch stays": "この worktree を消す（ブランチは残る）",
    "with --remove: remove it even with uncommitted changes or commits not pushed, which are lost": "--remove と使い、未コミットの変更や未 push のコミットがあっても消す（それらは失われる）",
    "make it in its own folder and branch (worktrees/<slug>); the default in a Git repository. With this, fail rather than make it here":
        "専用のフォルダとブランチ（worktrees/<slug>）に作る。Git のリポジトリでは既定。付けると、作れないときにこのフォルダに作らず止まる",
    "make it in this folder, on the current branch, instead of in a worktree": "worktree でなく、このフォルダの今のブランチに作る",
    "Made in this folder, not in a worktree: {reason}": "worktree でなく、このフォルダに作りました: {reason}",
    "* The first page looks like a working paper or a manuscript, not the published version. Its numbers and pages may differ: attach the published PDF in Zotero, or say in the card's notes which version you read":
        "* 1 ページ目がワーキングペーパーか原稿の版に見えます。掲載版とは数値やページが違うことがあります。掲載版の PDF を Zotero に添付するか、読んだ版をカードのメモに書いてください",
    "Added, but Zotero does not show {numbers} in the collection \"{name}\" yet. If it stays so, the library may hold another item for the same paper: merge them in Zotero (Duplicate Items)":
        "足しましたが、Zotero ではまだ {numbers} がコレクション「{name}」にありません。このままなら、同じ論文の別のアイテムがライブラリにあるのかもしれません。Zotero で統合してください（重複アイテム）",
    "The years of {n|# included paper|# included papers} could not be checked against the journal issues (Crossref did not answer). Run `priorwork check` again later":
        "採用論文 {n} 本の年を、掲載号と照合できませんでした（Crossref が応答しません）。後で `priorwork check` をもう一度実行してください",
    "with --add: also add them to this collection, such as the one an Octavo project pulls from (repeat for several; the survey stays linked to its own)":
        "--add と使い、このコレクションにも入れる（Octavo のプロジェクトが読むコレクションなど。繰り返せる。サーベイの結び付けは変わらない）",
    "{n|# citation|# citations} in the text for the Octavo project {project} cannot become [@key]: {citations}. Write {n|it|them} as in the report's references":
        "Octavo のプロジェクト {project} への本文の引用 {n} 件を [@key] にできません: {citations}。レポートの参照文献の書き方に合わせてください",
    "{n|# citation|# citations} could not become [@key] and {n|stays|stay} as written: {citations}. Write {n|it|them} as in the report's references, and export again":
        "引用 {n} 件を [@key] にできず、書いたままになっています: {citations}。レポートの参照文献の書き方に合わせて、書き出し直してください",
    "For the author (not text for the manuscript)": "著者へ（原稿の本文には入れない）",
    "--purpose is no longer needed: one report from a manuscript covers what to add, the check of its citations and advice":
        "--purpose は不要になりました。原稿からのレポートは 1 本で、補完・引用の点検・助言を扱います",
    "  new ... --manuscript PATH  start from your manuscript: what to add and where, a check of its citations, advice on it":
        "  new ... --manuscript PATH  原稿から始める（どこに何を足すか・引用の点検・原稿への助言）",
    "Write the report on the manuscript: what it lacks, what to add and where (the author's marks first), the check of its citations and comments, then export it":
        "原稿のレポートを書く（欠け、どこに何を足すか。作者の印を先に。引用の点検とコメント）。それから書き出す",
    "your manuscript (a file in any format, or a folder under manuscripts/ with the manuscript and its tables): the survey then says what to add and where, checks its citations and advises on it":
        "原稿（形式は問わない。ファイル、または原稿と結果の表を入れた manuscripts/ の下のフォルダ）。サーベイは、どこに何を足すかを示し、引用を点検し、原稿に助言する",
    # レポートの章（section）・印刷されたページ
    "  section SURVEY [N] [--file PATH]   show the report's sections, or write the text of one (from a file, or - for stdin)":
        "  section SURVEY [N] [--file PATH]   レポートの章の一覧・章の文章の表示と書き込み（ファイルか、- で標準入力から）",
    "show the report's sections, or read or write the text of one": "レポートの章の一覧。章の文章の表示と書き込み",
    "the section: its number, or part of its heading (default: list them)": "章の番号か、見出しの一部（省くと一覧）",
    "write the text in this file into the section, replacing what is there (- reads it from standard input)":
        "このファイルの文章を章に書き込み、今の文章と差し替える（- なら標準入力から読む）",
    "No single section matches \"{ref}\". The sections: {titles}": "\"{ref}\" に当たる章が 1 つに決まりません。章: {titles}",
    "The section \"{title}\" is regenerated by priorwork, so text cannot be written into it":
        "\"{title}\" は priorwork が作り直す章なので、文章を書き込めません",
    "The text may not hold a heading of level 1 or 2 (use ### inside a section): give one section at a time, without its heading":
        "文章に # や ## の見出しは入れられません（章の中では ### を使う）。1 章ずつ、章の見出しを除いて渡してください",
    "The text may not hold the marks of a managed block (<!-- BEGIN … -->)":
        "文章に管理ブロックの印（<!-- BEGIN … -->）は入れられません",
    "Say which section to write: its number, or part of its heading": "書き込む章を、番号か見出しの一部で指定してください",
    "The text is empty, so nothing was written": "文章が空なので、何も書きませんでした",
    "regenerated by priorwork": "priorwork が作り直す章",
    "Printed page numbers: {first}-{last} (page N of the PDF is p. {offset} + N). If this is the published version, give these in the card":
        "印刷されたページ番号: {first}-{last}（PDF の N ページ目は p. {offset} + N）。掲載版なら、カードにはこの番号を書く",
    "{label}: the PDF has the page numbers {printed} printed on it, but the paper is registered as pp. {pages}. If the PDF is the published version, correct them: `priorwork fix {name} {number} --pages {printed}`":
        "{label}: PDF に印刷されたページ番号は {printed} ですが、登録は pp. {pages} です。掲載版の PDF なら `priorwork fix {name} {number} --pages {printed}` で直してください",
    # ほかの分野のサーベイ（disciplines.GENERAL）。カードの欄はレポートから読み返す
    "Subject / data": "対象・データ",
    "Problem": "課題",
    "Data / benchmarks": "データ・ベンチマーク",
    "Compared with": "比較対象",
    "Code (where it is published)": "コード（公開先）",
    "Code": "コード",
    "📝 Preprint (not peer reviewed)": "📝 プレプリント（査読前）",
    "computer science, mathematics and engineering only (papers with no field are kept)": "情報科学・数学・工学だけ（分野の無い論文は残す）",
    "Presented at {venue} according to Semantic Scholar; the DOI is the arXiv version":
        "Semantic Scholar によれば {venue} で発表された論文。DOI は arXiv 版のもの",
    "{label}: a preprint, not peer reviewed. Look for a published version, and say in the text that it is a preprint":
        "{label}: 査読前のプレプリントです。掲載版を探し、本文で引くときはプレプリントと書いてください",
    "Method": "方法",
    "Venue": "掲載先",
    "📄 Journal article": "📄 学術誌の論文",
    "🎤 Conference paper": "🎤 学会論文",
    "📕 Book or chapter": "📕 書籍・書籍の章",
    "the kind of publication only (journal article, conference paper, …); no journal list is checked":
        "掲載の種類だけ（学術誌・学会など）。収録リストでは判定しない",
    "--ssci-only does not apply to a general survey: its journals are not checked against a list":
        "general のサーベイでは --ssci-only を使えません（雑誌を収録リストで判定しないため）",
    # 医学のサーベイのカード（disciplines.MEDICAL。これもレポートから読み返す）
    "Clinical question": "臨床上の問い",
    "Population / setting": "対象集団・場",
    "Intervention or exposure (and comparator)": "介入・曝露（と対照）",
    "Outcomes": "アウトカム",
    "Study design": "研究デザイン",
    "Main findings (effect sizes with 95% CI)": "主な結果（効果量と95%信頼区間）",
    "Question": "問い",
    "Population": "対象集団",
    "Intervention / exposure": "介入・曝露",
    "Basis of the journal status": "雑誌の判定の根拠",
    "Kind of review": "レビューの種類",
    "narrative review prepared with an AI agent; not a systematic review and not clinical guidance":
        "AI エージェントと作った叙述的レビュー。システマティックレビューでも診療指針でもない",
    "PubMed's record of each paper (MEDLINE)": "論文ごとの PubMed の記録（MEDLINE）",

    # -- レポートの管理ブロック（survey.py） ----------------------------------------------
    "Research question": "リサーチクエスチョン",
    "Period": "対象期間",
    "Fields": "分野",
    "Inclusion criteria": "採用基準",
    "Exclusion criteria": "除外基準",
    "(not set — set it with `priorwork scope`)": "（未設定 — `priorwork scope` で設定）",
    "Depth": "深さ",
    "Manuscript": "原稿",
    "Role": "役割",
    "Basis of the SSCI status": "SSCI 判定の根拠",
    "checked against the Clarivate list ({file})": "Clarivate 収録リスト照合（{file}）",
    "guessed from the journal name with the built-in list of major journals (verify)": "内蔵の主要誌リストによる誌名推定（要確認）",
    "Paper": "論文",
    "Journal": "掲載誌",
    "X": "X",
    "Y": "Y",
    "Checked": "確認",
    "needs checking": "要確認",
    "(No included papers yet)": "（採用した論文はまだありません）",
    "Unregistered paper (register it with `priorwork add`)": "未登録の論文（`priorwork add` で登録してください）",
    "TL;DR (generated by Semantic Scholar)": "TL;DR（Semantic Scholar 自動生成）",
    "Abstract": "要旨",
    "(no abstract)": "（要旨なし）",
    "no DOI": "DOI なし",
    "cited by {n}": "被引用数 {n}",
    "Counts": "件数",
    "Flow": "流れ",
    "{searches|# search|# searches} and {snowballs|# citation chase|# citation chases} ({hits|# hit|# hits} in all)":
        "検索 {searches} 回・引用をたどる {snowballs} 回（延べ {hits} 件ヒット）",
    "{n|# paper|# papers} after removing duplicates (search {search} / citations {snowball} / added by hand {manual})":
        "重複を除いて {n} 件（検索で見つけた {search} / 引用から {snowball} / 手動登録 {manual}）",
    "included {included}, maybe {maybe}, excluded {excluded}, not screened {candidate}":
        "採用 {included}・保留 {maybe}・除外 {excluded}・未選別 {candidate}",
    "Decisions revised": "採否の見直し",
    "{n} ({numbers}; see the history with `priorwork list`)": "{n} 件（{numbers}。経緯は `priorwork list` で確認）",
    "Reasons for exclusion": "除外理由",
    "{reason} ({n})": "{reason}（{n}）",
    "no reason given": "理由未記入",
    " ({reason})": "（{reason}）",
    ", ": "、",
    " and more": "ほか",
    "Time": "日時",
    "Kind": "種類",
    "Query / target": "クエリ・対象",
    "Conditions": "条件",
    "Hits": "ヒット",
    "New candidates": "新規候補",

    # -- SSCI の判定（ssci.BADGE） -----------------------------------------------------
    "✅ SSCI (checked against the list)": "✅ SSCI収録（リスト照合済）",
    "🟡 Probably SSCI (guessed from the journal name; verify)": "🟡 SSCI収録の可能性大（誌名推定・要確認）",
    "🔍 Journal (SSCI not verified)": "🔍 学術誌（SSCI未確認）",
    "⚪ Not in SSCI (checked against the list)": "⚪ SSCI非収録誌（リスト照合）",
    "📕 Book (outside SSCI)": "📕 書籍（SSCI対象外）",
    "✅ SCIE (checked against the list)": "✅ SCIE収録（リスト照合済）",
    "✅ MEDLINE (indexed, per PubMed)": "✅ MEDLINE索引済（PubMed の記録）",
    "🔍 In PubMed (not indexed for MEDLINE)": "🔍 PubMed 収載（MEDLINE 未索引）",
    "🔍 Journal (not found in PubMed)": "🔍 学術誌（PubMed に見つからない）",
    "❓ Unknown venue": "❓ 掲載誌不明",
    "❌ Working paper / preprint": "❌ ワーキングペーパー / プレプリント",

    # -- 読むための版（export.py） -----------------------------------------------------
    "(card not filled in)": "（カード未記入）",
    "(not written)": "（未記入）",
    "(not set)": "（未設定）",
    "Draft": "下書き",
    ". ": "。",
    ".": "。",
    "{n|# paper card is|# paper cards are} still \"{unchecked}\" ({numbers})": "確認レベルが「{unchecked}」の論文カード {n} 件（{numbers}）",
    "empty sections: {names}": "未記入の節: {names}",
    "`priorwork check` reports {n|# ERROR|# ERRORs}": "`priorwork check` の ERROR が {n} 件",
    "The format is one of {choices}: {fmt}": "形式は {choices} のいずれかです: {fmt}",
    "Word output needs pandoc (https://pandoc.org/). You can also export HTML and print it to PDF from a browser":
        "Word 形式には pandoc が必要です（https://pandoc.org/）。HTML を書き出してブラウザで印刷（PDF）もできます",
    "The report has no draft of the manuscript ({anchor} before its heading). "
    "Only a survey made with `priorwork new --manuscript` has one":
        "レポートに原稿の下書きの節がありません（見出しの前に {anchor}）。"
        "下書きの節があるのは `priorwork new --manuscript` で作ったサーベイだけです",
    "The draft of the manuscript is not written yet": "原稿の下書きがまだ書かれていません",
    "References": "参考文献",

    # -- 状態ファイル（survey.py） -----------------------------------------------------
    "The manuscript is not found: {path}": "原稿が見つかりません: {path}",
    "{name} was written by a newer priorwork (format v{version}; this one reads v{supported}). "
    "Update it with `priorwork upgrade`":
        "{name} は新しい版のエンジンで作られています（形式 v{version}、このエンジンは v{supported}）。"
        "`priorwork upgrade` でエンジンを更新してください",
    "The state file": "状態ファイル",
    "depth is one of {choices}: {depth}": "depth は {choices} のどちらかです: {depth}",
    "{name} already exists": "{name} は既に存在します",
    "No survey matches {ref} (see the list with `priorwork status`)": "サーベイが見つかりません: {ref}（`priorwork status` で一覧を確認）",
    "More than one survey matches: {names}": "複数のサーベイが該当します: {names}",
    "The state file is missing: {path}": "状態ファイルがありません: {path}",
    "The report is missing: {path}": "レポートがありません: {path}",
    "#{number} is not in this survey": "#{number} はこのサーベイにありません",
    "(not created yet)": "（まだありません）",
    "A value cannot contain both a quote (') and spaces or #: {value}": "値に ' と空白・# を同時に含めることはできません: {value}",
    "A value must be on one line: {key}": "値は1行で指定してください: {key}",
    "Could not read {file}: {error}": "{file} を読めませんでした: {error}",
    "File not found: {path}": "ファイルが見つかりません: {path}",
    "Give the settings as a JSON object on stdin: {error}": "設定は標準入力に JSON のオブジェクトで渡してください: {error}",
    "Imported the SSCI list: {file} ({n|# journal|# journals})": "SSCI リストを取り込みました: {file}（{n} 誌）",
    "Unknown settings: {names}": "扱えない設定です: {names}",
    "Updated: {names}": "更新しました: {names}",
    "import the SSCI list downloaded from the Master Journal List": "Master Journal List からダウンロードした SSCI リストを取り込む",
    "not set": "未設定",
    "read the values to write as a JSON object from stdin (an empty string removes one)": "書き込む値を標準入力から JSON のオブジェクトで読む（空文字で削除）",
    "set": "設定済み",
    "#{number} is not included, so it has no card": "#{number} は採用論文ではないため、カードがありません",
    "Unknown card fields: {names} (use {known})": "カードに無い欄です: {names}（使える欄: {known}）",
    "The evidence level is one of: {keys}": "確認レベルは次のいずれかです: {keys}",
    "Give each field as KEY=VALUE: {item}": "欄は 欄=値 の形で指定してください: {item}",
    "Managed blocks are missing: {names} (restore `<!-- BEGIN priorwork:{first} -->` … `<!-- END priorwork:{first} -->`)":
        "管理ブロックが見つかりません: {names}（`<!-- BEGIN priorwork:{first} -->` 〜 `<!-- END priorwork:{first} -->` を復元してください）",

    # -- 検査（check.py） ------------------------------------------------------------
    "The Markdown does not match the state file. Run `priorwork render`":
        "Markdown が状態ファイルと一致していません。`priorwork render` を実行してください",
    "{label}: the evidence level must be one of {levels}: {value}": "{label}: 確認レベルが不正です（{levels} のいずれか）: {value}",
    "{label}: the evidence level is still \"{unchecked}\"": "{label}: 確認レベルが「{unchecked}」のままです",
    "{label}: some fields are empty ({fields})": "{label}: 未記入の欄があります（{fields}）",
    "{label}: not an SSCI journal ({badge})": "{label}: SSCI 収録誌ではありません（{badge}）",
    "{label}: not in MEDLINE or SCIE ({badge})": "{label}: MEDLINE・SCIE の雑誌ではありません（{badge}）",
    "{label}: this paper has been retracted. Exclude it (if the survey is about the retraction itself, say so in your report)":
        "{label}: この論文は撤回されています。除外してください（撤回そのものを扱うサーベイなら、報告にそう書いてください）",
    "Retracted: do not rely on this paper (the retraction is recorded in PubMed or OpenAlex)":
        "撤回済み: この論文に依拠しないでください（PubMed か OpenAlex に撤回の記録があります）",
    "the discipline is one of {choices}: {discipline}": "分野は {choices} のどれかです: {discipline}",
    "could not read the response: {error}": "応答を読めませんでした: {error}",
    "{error} → the citation counts of the PubMed results are not filled in": "{error} → PubMed の結果の被引用数は補えませんでした",
    "{error} → PubMed's details are not added": "{error} → PubMed の情報は付けられませんでした",
    "{error} → only the S2 results (PubMed was not searched)": "{error} → S2 の結果だけです（PubMed は検索していません）",
    "{error} → only the PubMed results": "{error} → PubMed の結果だけです",
    "PubMed does not know the PMID {id}": "PubMed にこの PMID はありません: {id}",
    "PMC has no open full text ({id})": "PMC に公開された本文がありません（{id}）",
    "Imported the SCIE list: {file} ({n|# journal|# journals})": "SCIE リストを取り込みました: {file}（{n} 誌）",
    "import the SCIE list downloaded from the Master Journal List": "Master Journal List からダウンロードした SCIE リストを取り込む",
    "SCIE journal list": "SCIE 収録リスト",
    "Not set (not needed: no survey is in the social sciences)": "未設定（不要: 社会科学のサーベイがありません）",
    "Not set (optional, for medical surveys: `priorwork settings --import-scie CSV`)": "未設定（任意。医学のサーベイ用: `priorwork settings --import-scie CSV`）",
    "No key (optional: it works, at 3 requests a second)": "キーなし（任意。毎秒 3 件までで動きます）",
    "Left out {n|# paper|# papers} outside the field {field} (e.g. {example}). To keep them, add --field all":
        "分野 {field} の外の論文を {n} 本除きました（例: {example}）。残すなら --field all を付けてください",
    "Left out {n|# letter, editorial or comment|# letters, editorials and comments} (by PubMed's publication type). To keep them, add --include-preprints":
        "レター・論説・コメントを {n} 本除きました（PubMed の出版の種類による）。残すなら --include-preprints を付けてください",
    "Currently indexed for MEDLINE (NLM Catalog)": "現在 MEDLINE に索引されています（NLM Catalog）",
    "Not found among the journals currently indexed for MEDLINE (NLM Catalog)": "現在 MEDLINE に索引されている雑誌には見つかりません（NLM Catalog）",
    "also ask the NLM Catalog whether MEDLINE indexes it now": "現在 MEDLINE に索引されているかも NLM Catalog で確かめる",
    "social (the default), medical, cs or general: a clinical survey searches PubMed too, judges journals by MEDLINE and SCIE, and has PICO cards and its own report; cs is for computer science and AI: conference papers and preprints count, and cards ask for benchmarks and baselines; general is for other fields: it searches every field. Neither checks journals against a list":
        "social（既定）・medical・cs・general: 臨床のサーベイは PubMed も検索し、雑誌を MEDLINE と SCIE で判定し、PICO のカードと専用のレポートを使う。cs は情報科学・AI 用で、学会論文とプレプリントも対象にし、カードはベンチマークと比較対象を聞く。general はほかの分野用で、すべての分野を検索する。どちらも雑誌を収録リストで判定しない",
    "where to search (auto: PubMed and S2 in a medical survey, else S2; pubmed: PubMed and S2; s2: S2 only)":
        "検索先（auto: 医学のサーベイは PubMed と S2、ほかは S2 / pubmed: PubMed と S2 / s2: S2 だけ）",
    "social / medical / cs: leave out papers outside that field / all (default: the survey's setting; all without --into)":
        "social / medical / cs: その分野の外の論文を除く / all（既定: サーベイの設定。--into が無ければ all）",
    "the fields that searches into the survey keep (social: leave out papers outside the social sciences, the default for new surveys; medical: the same for medicine and the life sciences, the default for medical surveys; cs: for computer science, mathematics and engineering, the default for cs surveys; all: keep everything)":
        "サーベイへの検索で残す分野（social: 社会科学の外の論文を除く。新しいサーベイの既定 / medical: 医学・生命科学について同じ。医学のサーベイの既定 / cs: 情報科学・数学・工学について同じ。情報科学のサーベイの既定 / all: すべて残す）",
    "medicine and the life sciences only (papers with no field are kept)": "医学・生命科学だけ（分野の無い論文は残す）",
    "only papers in SSCI journals (including guessed ones); in a medical survey, only papers in MEDLINE or SCIE":
        "SSCI 収録（推定含む）誌の論文だけにする。医学のサーベイでは MEDLINE・SCIE の論文だけ",
    "also include working papers, preprints, books and unknown venues (and, from PubMed, letters, editorials and comments)":
        "WP・プレプリント・書籍・掲載誌不明も含める（PubMed のレター・論説・コメントも）",
    "{file} has no journal title or ISSN column. Download the list as CSV from the Master Journal List":
        "{file} に誌名・ISSN の列がありません。Master Journal List からリストを CSV でダウンロードしてください",
    "The citation \"{cite}\" in the text has no registered paper "
    "(check that it exists with `priorwork get`, then register it with `priorwork add`). "
    "If it is not a paper for this survey (e.g. a data source named in a card), "
    "write `<!-- priorwork:ignore-citation {cite} -->` next to it":
        "本文中の引用「{cite}」に対応する論文が登録されていません（`priorwork get` で実在を確認し、`priorwork add` で登録）。"
        "このサーベイの論文でないもの（カードに書いたデータの出典など）なら、そばに "
        "`<!-- priorwork:ignore-citation {cite} -->` と書いてください",
    "The citation \"{cite}\" in the text is {numbers}, which is not included ({statuses})":
        "本文中の引用「{cite}」は {numbers} ですが、採用になっていません（{statuses}）",
    "No included paper is \"{year}\" in the citation \"{cite}\"": "本文中の引用「{cite}」の「{year}」に当たる採用論文がありません",
    " (only one included paper has this author and year, so it needs no a/b)":
        "（同じ著者・年の採用論文は 1 本だけなので a/b は不要です）",
    "The citation \"{cite}\" in the text matches several included papers ({assigned}). "
    "Tell them apart as {year}a / {year}b, as the references do":
        "本文中の引用「{cite}」は採用論文の複数に当たります（{assigned}）。参照文献に合わせて {year}a / {year}b のように区別してください",
    "Not checked, taken for an organisation or a table/figure number: {cites} "
    "(if one is a paper, register it with `priorwork add`)":
        "組織名・図表番号とみなして照合しなかった引用: {cites}（論文なら `priorwork add` で登録）",
    "The DOI {doi} in the text is not registered": "本文中の DOI {doi} が登録されていません",
    "The manuscript {path} is not found. If it moved, set it again with "
    "`priorwork scope {name} --manuscript <path>`":
        "原稿 {path} が見つかりません。動かしたなら `priorwork scope {name} --manuscript <パス>` で設定し直してください",
    "{label}: OpenAlex does not know the DOI {doi}": "{label}: DOI {doi} が OpenAlex に見つかりません",
    "{label}: the DOI points to another title: \"{title}\". If the DOI is right, "
    "record why with `priorwork fix {name} {number} --confirm \"<reason>\"`":
        "{label}: DOI が別タイトルを指しています: \"{title}\"。DOI が正しければ、"
        "`priorwork fix {name} {number} --confirm \"<理由>\"` で理由を記録してください",
    "{label}: if you have checked the details and they are right, record why with "
    "`priorwork fix {name} {number} --confirm \"<reason>\"` (a working-paper DOI: add "
    "the published version with `priorwork add`, which replaces it)":
        "{label}: 書誌を確かめて正しければ、`priorwork fix {name} {number} --confirm \"<理由>\"` で理由を記録してください"
        "（WP 版の DOI なら、掲載版を `priorwork add` すると置き換わります）",
    "The full text of {numbers} has far fewer pages than the journal pages (perhaps only the "
    "publisher's preview). Get the whole PDF and run `priorwork fulltext` again; until then, "
    "do not fill the card from it":
        "{numbers} の本文は、掲載誌のページ数よりずっと少ない（出版社のプレビューだけかもしれません）。"
        "PDF の全体を用意して `priorwork fulltext` をやり直してください。それまでは、この本文でカードを書かないでください",
    "{n|# candidate is|# candidates are} not screened yet (`priorwork list {name} --status candidate maybe`)":
        "未選別の候補が {n} 件あります（`priorwork list {name} --status candidate maybe`）",
    "No paper is included yet": "採用した論文がまだありません",
    "The depth is full, but the citations have not been chased (`priorwork snowball {name}`). "
    "If quick is enough, change it with `priorwork scope {name} --depth quick`":
        "深さが full ですが、引用をたどっていません（`priorwork snowball {name}`）。"
        "quick で足りるなら `priorwork scope {name} --depth quick` に変えてください",
    "The depth is full, but {n|# card is|# cards are} \"{abstract}\" without trying the full text "
    "(`priorwork fulltext {name} N`): {numbers}":
        "深さが full ですが、本文を試さずに「{abstract}」のカードが {n} 件あります（`priorwork fulltext {name} N`）: {numbers}",
    "The full text was fetched, but {n|# card is|# cards are} still \"{abstract}\" (fill them in from the full text): "
    "{numbers}":
        "本文を取得したのに「{abstract}」のままのカードが {n} 件あります（本文から記入する）: {numbers}",
    "No full text could be found for {numbers}, so {n|its card is|their cards are} \"{abstract}\". "
    "Attach the PDF in Zotero (or give it with `--pdf`) to read it":
        "{numbers} は本文が見つからなかったため「{abstract}」です（{n} 件）。Zotero に PDF を添付する"
        "（または `--pdf` で渡す）と本文で確かめられます",
    "The draft of the manuscript cites {n|# paper|# papers} not checked against the full text: {numbers}":
        "原稿の下書きが、本文で確かめていない論文を {n} 件引用しています: {numbers}",

    # -- 文献 API（api.py） -----------------------------------------------------------
    "an HTML error page": "HTML のエラーページ",
    "May be a book review or comment (guessed from the title or the page range)": "書評・コメントの可能性（タイトルの形式またはページ数から推定）",
    "rate limited (HTTP 429)": "レート制限 (HTTP 429)",
    "{reason}. Retrying in {seconds} s ({attempt}/{max})": "{reason}。{seconds}秒待って再試行します ({attempt}/{max})",
    "gave up after {n|# retry|# retries} ({detail})": "{n} 回再試行しても成功しませんでした（{detail}）",
    "network error: {error}": "ネットワークエラー: {error}",
    "the publisher does not make the {kind} public": "{kind} は出版社により非公開",
    "OpenAlex can only look up a DOI or an OpenAlex ID: {id}": "DOI / OpenAlex ID 以外は OpenAlex で引けません: {id}",
    "No DOI": "DOI なし",
    "{error} → the DOIs are not checked with OpenAlex (the details from S2 are kept)":
        "{error} → OpenAlex での DOI 照合をスキップします（S2 の書誌情報のまま）",
    "DOI not verified": "DOI 未照合",
    "OpenAlex does not know the DOI (verify the DOI)": "OpenAlex に DOI が見つからない（DOI 要確認）",
    "The DOI points to another title: \"{title}\" (verify the DOI)": "DOI が別タイトルを指している: \"{title}\"（DOI 要確認）",
    "S2 gives the journal as \"{journal}\", but the DOI is a working paper / preprint version "
    "(find the DOI of the published version)":
        "S2 上の掲載誌は「{journal}」だが DOI は WP / プレプリント版（掲載版の DOI を確認）",
    "There is no DOI, so OpenAlex cannot look it up: {id}": "DOI が無いため OpenAlex で照合できません: {id}",
    "Not in Semantic Scholar; fetching it from OpenAlex: {id}": "Semantic Scholar に見つからないため OpenAlex で取得します: {id}",
    "{id} is in neither Semantic Scholar nor OpenAlex (perhaps a domestic journal, a very recent paper or a wrong DOI)":
        "{id} は Semantic Scholar にも OpenAlex にも見つかりません（国内誌・ごく最近の論文・DOI の誤りなどの可能性）",
    "{error}: {id} → fetching it from OpenAlex (by citations)": "{error}: {id} → OpenAlex で取得します（被引用数順）",

    # -- 本文の取得（fulltext.py） ------------------------------------------------------
    "Could not download the PDF (HTTP {status}): {url}": "PDF をダウンロードできません（HTTP {status}）: {url}",
    "The PDF is too large (>{mb} MB): {url}": "PDF が大きすぎます（>{mb}MB）: {url}",
    "Not a PDF (probably the publisher's landing page): {url}": "PDF ではありません（出版社のランディングページの可能性）: {url}",
    "No such file: {path}": "ファイルがありません: {path}",
    "No PDF in the local Zotero ({path})": "ローカルの Zotero（{path}）に PDF なし",
    "Not in the Zotero library (matched by DOI and title)": "Zotero ライブラリに未登録（DOI・タイトルで照合）",
    "In Zotero, but no PDF is attached": "Zotero に登録済みだが PDF の添付なし",
    "Zotero has no indexed full text": "Zotero の索引済み本文テキストなし",
    "No open-access PDF": "オープンアクセス版の PDF なし",
    "No full-text PDF was found:": "本文 PDF が見つかりません:",
    "Attach the PDF in Zotero, or give it with `--pdf <path>`": "Zotero で PDF を添付するか、`--pdf <パス>` で指定してください",
    "Could not extract text from the PDF (probably a scanned image): {source}":
        "PDF からテキストを抽出できませんでした（スキャン画像の PDF の可能性）: {source}",

    # -- Zotero（zotero.py） ----------------------------------------------------------
    "Cannot connect: {error}": "接続できません: {error}",
    "HTTP {status}. Retrying in {seconds} s": "HTTP {status}。{seconds}秒待って再試行します",
    "Authentication failed (HTTP {status}). Check the key, user ID and password in .env, "
    "and the key's permissions (library access)":
        "認証に失敗しました（HTTP {status}）。.env のキー・ユーザー ID・パスワードと、キーの権限（library access）を確認してください",
    "Gave up after too many retries": "再試行の上限に達しました",
    "Cannot read the library (HTTP {status}): {detail}": "ライブラリを取得できません（HTTP {status}）: {detail}",
    "The Zotero library has {n} items for \"{title}\" ({keys}); using {key}. Merge them in Zotero (Duplicate Items)":
        "Zotero のライブラリに「{title}」が {n} 件あります（{keys}）。{key} を使います。Zotero の「重複アイテム」で統合してください",
    "A linked file ({name}) is not synced to the server, so it cannot be fetched":
        "リンクされたファイル（{name}）はサーバーに同期されないため取得できません",
    "{file} is not on the WebDAV server (Zotero may not have synced the file yet)":
        "WebDAV に {file} がありません（Zotero でファイルが未同期の可能性）",
    "Cannot fetch from WebDAV (HTTP {status}): {url}": "WebDAV から取得できません（HTTP {status}）: {url}",
    "The file is not in Zotero File Storage (if you sync with WebDAV, set ZOTERO_WEBDAV_URL)":
        "Zotero File Storage にファイルがありません（WebDAV 同期の場合は ZOTERO_WEBDAV_URL を設定）",
    "Cannot fetch from Zotero File Storage (HTTP {status})": "Zotero File Storage から取得できません（HTTP {status}）",
    "The file fetched is not a PDF": "取得したファイルが PDF ではありません",
    "Cannot fetch the full text (HTTP {status})": "本文テキストを取得できません（HTTP {status}）",
    "not set (Zotero File Storage is used)": "未設定（Zotero File Storage を使う）",
    "connected": "接続できました",
    "authentication failed (HTTP {status})": "認証に失敗しました（HTTP {status}）",
    "folder not found (check that ZOTERO_WEBDAV_URL ends in .../zotero/)":
        "フォルダが見つかりません（ZOTERO_WEBDAV_URL の末尾が .../zotero/ になっているか確認）",
    "unexpected response (HTTP {status})": "想定外の応答（HTTP {status}）",
    "The file on the WebDAV server is not a readable ZIP": "WebDAV のファイルが ZIP として読めません",
    "There is no PDF in the ZIP": "ZIP の中に PDF がありません",
    "The PDF is too large ({mb} MB)": "PDF が大きすぎます（{mb}MB）",
    "The file in the ZIP is not a PDF": "ZIP の中のファイルが PDF ではありません",

    # -- ワークスペース（scaffold.py） ---------------------------------------------------
    "AGENTS.md and the skills do not match the engine's version. Update them with `./priorwork sync`":
        "AGENTS.md・スキルがエンジンの版と一致しません。`./priorwork sync` で更新してください",
    "Some files were changed by hand ({files}); `./priorwork sync` leaves them alone. "
    "Move your own instructions to AGENTS.local.md and restore them with `./priorwork sync --force`":
        "手元で変更されているファイルがあります（{files}）。`./priorwork sync` は上書きしません。"
        "独自の指示は AGENTS.local.md に移し、`./priorwork sync --force` で元に戻してください",
    "This is the engine's own repository. Run it in a workspace directory":
        "ここはエンジン自身のリポジトリです。ワークスペースのディレクトリで実行してください",
    "Could not look up the latest version on PyPI: {error}": "PyPI で最新の版を確認できませんでした: {error}",
    "Give the version as X.Y.Z: {version}": "版は X.Y.Z の形で指定してください: {version}",
    "pip install failed (requirements.txt was restored): {error}":
        "pip install に失敗しました（requirements.txt は元に戻しました）: {error}",

    # -- 診断（doctor.py） ------------------------------------------------------------
    "Layout": "構成",
    "Missing directories: {dirs} (create them with `priorwork init`)": "ディレクトリがありません: {dirs}（`priorwork init` で作成）",
    "reports/ and .priorwork/ are there ({root})": "reports/ と .priorwork/ があります（{root}）",
    "Workspace language": "ワークスペースの言語",
    "{lang} (reports, AGENTS.md and the skills)": "{lang}（レポート・AGENTS.md・スキル）",
    "Display language": "表示の言語",
    "{lang} (PRIORWORK_LANG, or the locale)": "{lang}（PRIORWORK_LANG、無ければロケール）",
    "AGENTS.md and skills": "AGENTS.md・スキル",
    "They match the engine's version": "エンジンの版と一致しています",
    "Engine version": "エンジンの版",
    "requirements.txt says {pinned}, but {installed} is installed (`./priorwork upgrade` or `pip install -r requirements.txt`)":
        "requirements.txt は {pinned} ですが、インストール済みは {installed} です（`./priorwork upgrade` か `pip install -r requirements.txt`）",
    " (requirements.txt: {pinned})": "（requirements.txt: {pinned}）",
    "Not a Git repository. Run `git init`, then create a private repository on GitHub and push":
        "Git のリポジトリではありません。`git init` し、GitHub に非公開リポジトリを作って push してください",
    ".env in Git": ".env の管理",
    ".env is committed to Git. Remove it with `git rm --cached .env` and issue new API keys":
        ".env が Git に登録されています。`git rm --cached .env` で外し、API キーを再発行してください",
    ".env is not in .gitignore. Fix .gitignore with `./priorwork sync`":
        ".env が .gitignore に入っていません。`./priorwork sync` で .gitignore を直してください",
    "No remote. Publish it as a private repository on GitHub (VS Code: the sidebar's Publish to GitHub; or `gh repo create <name> --private --source=. --push`)":
        "リモートがありません。GitHub に非公開リポジトリとして公開してください（VS Code ではサイドバーの「GitHub に公開」、または `gh repo create <名前> --private --source=. --push`）",
    "The remote is not GitHub: {urls}": "リモートが GitHub ではありません: {urls}",
    "Remote: {urls}": "リモート: {urls}",
    "An API key is set": "API キーが設定されています",
    "No API key. Requests share a public pool, so searches often fail with HTTP 429":
        "API キー未設定。共有枠のため HTTP 429 で検索が失敗しやすくなります",
    "Set": "設定されています",
    "No key or e-mail (it works, with a daily usage cap)": "キー・メール未設定（使えますが、1 日の利用量に上限があります）",
    "SSCI journal list": "SSCI 収録リスト",
    "{file} ({n|# ISSN|# ISSNs})": "{file}（{n} 件の ISSN）",
    "Not set, so the SSCI status is guessed from the journal name (🟡). Import Clarivate's CSV in the settings (`priorwork settings --import-ssci CSV`)":
        "未設定。誌名による推定（🟡）になります。設定で Clarivate の CSV を取り込んでください（`priorwork settings --import-ssci CSV`）",
    "Not set (optional; with it, priorwork can see what is in Zotero and fetch full texts)":
        "未設定（任意。設定すると登録状況の確認と本文取得ができます）",
    "Found (`priorwork export --format docx` works)": "あります（`priorwork export --format docx` が使えます）",
    "Not found (optional; needed only for Word output, not for HTML)": "なし（任意。Word 形式で書き出すときだけ必要。HTML は不要）",
    "Semantic Scholar connection": "Semantic Scholar 接続",
    "OpenAlex connection": "OpenAlex 接続",
    "Responded": "応答しました",
    "Responded, but with no results": "応答しましたが、結果が空でした",
    "Zotero connection": "Zotero 接続",
    "WebDAV: {status}": "WebDAV: {status}",

    # -- CLI（cli.py） ---------------------------------------------------------------
    "Abstract: {text}": "要旨: {text}",
    "found in: {sources}": "見つけた所: {sources}",
    "No SSCI journal list is set, so the SSCI status is guessed from the journal name.":
        "SSCI 収録リストが未設定のため、SSCI 判定は誌名による推定です。",
    "new candidate": "新規候補",
    "already registered: {status}": "登録済: {status}",
    "updated: {path}": "更新: {path}",
    "removed: {path}": "削除: {path}",
    "skipped (not written by priorwork): {path}  → to overwrite it, `priorwork sync --force`":
        "スキップ（由来の分からないファイル）: {path}  → 上書きするなら `priorwork sync --force`",
    "skipped (changed by hand): {path}  → see the diff with `priorwork sync --diff`, overwrite with `--force`":
        "スキップ（手元で変更されている）: {path}  → 差分は `priorwork sync --diff`、上書きするなら `--force`",
    "no changes": "変更なし",
    "No differences": "差分はありません",
    "Workspace: {root} (priorwork {version}, {lang})": "ワークスペース: {root}（priorwork {version}、{lang}）",
    "Next: copy `.env.example` to `.env`, set your API keys and check with `./priorwork doctor`.\n"
    "    Make the first commit and push it to a private GitHub repository "
    "(e.g. `gh repo create <name> --private --source=. --push`).\n"
    "    Then start a survey with `./priorwork new \"<topic>\" --slug <slug>`":
        "次: `cp .env.example .env` で API キーを設定し、`./priorwork doctor` で確認します。\n"
        "    最初のコミットをして GitHub の非公開リポジトリに push します（例: `gh repo create <名前> --private --source=. --push`）。\n"
        "    その後、`./priorwork new \"<テーマ>\" --slug <slug>` でサーベイを始めます",
    "{ng|# problem|# problems} / {warn|# warning|# warnings}": "問題 {ng} / 注意 {warn}",
    " (check the connections with `priorwork doctor --online`)": "（接続の確認は `priorwork doctor --online`）",
    "Updated the engine to {version}. Review the changes with `git diff requirements.txt AGENTS.md .agent` and commit them.":
        "エンジンを {version} に更新しました。`git diff requirements.txt AGENTS.md .agent` で変更を確認してコミットします。",
    "Set the scope": "調査範囲を決める",
    "Search": "検索する",
    "Screen {n|# candidate|# candidates}": "候補 {n} 件を選別する",
    "Chase citations to find what was missed": "引用をたどって見落としを補う",
    "(Optional) chase citations if you worry about missed papers": "（任意）見落としが気になれば引用をたどる",
    "Add {n|# included paper|# included papers} to Zotero ({numbers})": "採用論文のうち Zotero 未登録 {n} 件（{numbers}）を Zotero に登録する",
    "Fill in {n|# card|# cards} from the abstracts ({numbers}); \"abstract only\" is fine":
        "カード未記入の採用論文 {n} 件（{numbers}）を要旨から埋める（確認レベルは「要旨のみ」でよい）",
    "Fill in {n|# card|# cards} from the full texts ({numbers})": "カード未記入の採用論文 {n} 件（{numbers}）を本文を取得して埋める",
    "Check": "検査する",
    "Write the version for reading (HTML)": "読むための版（HTML）を書き出す",
    "Write the draft of the manuscript's introduction, literature review and hypotheses, then export it":
        "原稿のイントロ・先行研究・理論と仮説の下書きを書き、書き出す",
    "No surveys yet. Create one with `priorwork new \"<topic>\" --slug <english_slug>`.":
        "サーベイはまだありません。`priorwork new \"<テーマ>\" --slug <english_slug>` で作成します。",
    "included {included} / maybe {maybe} / candidates {candidate} / excluded {excluded}":
        "採用 {included} / 保留 {maybe} / 候補 {candidate} / 除外 {excluded}",
    "Report: {path}": "レポート: {path}",
    "Archived on {date}. Bring it back with `priorwork archive {name} --undo`":
        "{date} にアーカイブしました。`priorwork archive {name} --undo` で戻せます",
    "No archived surveys.": "アーカイブしたサーベイはありません。",
    "({n|# archived survey|# archived surveys} not shown: `priorwork status --archived`)":
        "（アーカイブしたサーベイ {n} 件は表示していません: `priorwork status --archived`）",
    "Other surveys have the same topic: {names}. If this one redoes them, archive the old ones with "
    "`priorwork archive <survey>` (nothing is deleted)":
        "同じテーマのサーベイがあります: {names}。やり直しなら、古いほうを `priorwork archive <サーベイ>` で"
        "アーカイブしてください（何も消えません）",
    "Archived {name} (hidden from the list; the report and state stay). Undo with `priorwork archive {name} --undo`":
        "{name} をアーカイブしました（一覧に出なくなります。レポートと状態は残ります）。"
        "`priorwork archive {name} --undo` で戻せます",
    "Brought back {name}": "{name} を戻しました",
    "list the archived surveys instead": "アーカイブしたサーベイを一覧する",
    "archive a survey: hide it from the list, keeping its files": "サーベイをアーカイブする（ファイルは残し、一覧から隠す）",
    "bring it back": "アーカイブから戻す",
    "{path} could not be read, so `./priorwork` was not allowed in it. Add {rule} to permissions.allow yourself":
        "{path} を読めなかったため、`./priorwork` の許可を書き足していません。permissions.allow に {rule} を手で足してください",
    "Could not save the Zotero cache: {error}": "Zotero の一覧のキャッシュを保存できませんでした: {error}",
    "Manuscript: {path}": "原稿: {path}",
    "RQ: {question} | period: {years} | depth: {depth}": "RQ: {question} | 期間: {years} | 深さ: {depth}",
    "{n|# search|# searches}": "検索 {n} 回",
    "Next:": "次にやること:",
    "Created: {path}": "作成しました: {path}",
    "Next: priorwork search \"<English query>\" --into {name}": "次: priorwork search \"<英語クエリ>\" --into {name}",
    "{name}: {n|# paper|# papers} ({statuses})": "{name}: {n} 件（{statuses}）",
    "found by: {how}": "発見: {how}",
    "full text fetched": "本文取得済",
    "history: {trail}": "経緯: {trail}",
    "Error: {message}": "Error: {message}",
    "An exclusion needs a reason (--reason \"...\")": "除外には理由が必要です（--reason \"...\"）",
    "new": "新規",
    "already registered": "登録済",
    "* This is the author's manuscript ({version}), not the published version. Its pages are not the "
    "journal's: give the PDF page (the N of `=== page N ===`) and say so in the memo":
        "※ 掲載版ではなく著者の原稿（{version}）です。ページは掲載誌のものではないので、PDF のページ"
        "（`=== page N ===` の N）で書き、メモにそう書いてください",
    "On other branches (not merged into this one yet): {names}. To continue one, `git switch <name>`":
        "ほかのブランチにあるサーベイ（このブランチにまだマージされていない）: {names}。続けるなら `git switch <名前>`",
    "It is on the branch {branch}: switch to it with `git switch {branch}`":
        "ブランチ {branch} にあります。`git switch {branch}` で切り替えてください",
    "already registered; replaced {key} with this one": "登録済。{key} をこちらに置き換えました",
    "#{number}: replaced {old} with {new}": "#{number}: {old} を {new} に置き換えました",
    "Checked by hand: {reason}": "確認済み（手で確認）: {reason}",
    "{key} is already registered as #{number}": "{key} は #{number} として登録済みです",
    "* The PDF has only {pages} pages, but the paper has {expected} journal pages. It may be only the "
    "publisher's preview: get the whole PDF (attach it in Zotero, or give it with `--pdf`)":
        "※ PDF は {pages} ページしかありませんが、掲載誌では {expected} ページあります。出版社のプレビューだけかもしれません。"
        "PDF の全体を用意してください（Zotero に添付するか、`--pdf` で渡す）",
    "correct the details of a registered paper (published-version DOI, authors, year, title, journal, pages) "
    "or clear a warning you have checked":
        "登録した論文の書誌を直す（掲載版の DOI・著者・年・タイトル・誌名・ページ）、または確かめた警告を解除する",
    "replace the details with those of this DOI / ID (e.g. the published version of a working paper)":
        "この DOI / ID の書誌に置き換える（WP 版を掲載版にするときなど）",
    "the authors, separated by \";\" (e.g. \"Yuen Yuen Ang\")": "著者（「;」で区切る。例: \"Yuen Yuen Ang\"）",
    "the year": "年",
    "the title": "タイトル",
    "the journal (when the database gives the working-paper series instead)":
        "誌名（データベースが WP のシリーズ名を返したとき）",
    "the pages (e.g. 145-159)": "ページ（例: 145-159）",
    "… and {n} more": "…ほか {n} 本",
    "{doi} in Zotero is the same paper as #{number} ({other}). Correct the DOI of "
    "one of them (`priorwork fix {survey} {number} --id {doi}`)":
        "Zotero の {doi} は #{number}（{other}）と同じ論文です。どちらかの DOI を直してください"
        "（`priorwork fix {survey} {number} --id {doi}`）",
    "The databases give {got} for {asked} (the same paper under another DOI). Check it; "
    "the paper keeps the DOI they give":
        "データベースは {asked} に {got} を返しました（同じ論文の別の DOI）。確かめてください。論文の DOI は返された方になります",
    "clear the warnings after checking that the details are right, recording why":
        "書誌が正しいことを確かめたうえで、理由を記録して警告を解除する",
    "updated": "更新しました",
    "{n|# included paper is|# included papers are} not in Zotero: {numbers} (`priorwork zotero {name}`)":
        "Zotero 未登録の採用論文 {n} 件: {numbers}（`priorwork zotero {name}`）",
    " — no problems": " — 問題なし",
    "Written: {path}": "書き出しました: {path}",
    "Written as a draft (marked at the top):": "下書きとして書き出しました（冒頭に表示があります）:",
    "Full text: {path} ({pages} pages, {chars} characters)": "本文テキスト: {path}（{pages} ページ, {chars} 文字）",
    "Source: {source}": "取得元: {source}",
    "* This is PMC's full text, which has no page breaks. Check the PDF before giving page numbers.":
        "* PMC の本文で、ページの区切りがありません。ページを示すときは PDF で確かめてください。",
    "* This is Zotero's index text, which has no page breaks. Check the PDF before giving page numbers.":
        "※ Zotero の索引テキストのためページ区切りがありません。ページ番号を書くときは PDF で確認してください。",
    "* Extracted text can garble columns, tables and formulas. Check numbers against the page in the PDF too.":
        "※ 抽出テキストは段組み・表・数式が崩れていることがあります。数値は PDF の該当ページでも確認してください。",
    "Zotero is not set up. Set ZOTERO_API_KEY and ZOTERO_USER_ID in .env":
        "Zotero 連携が未設定です。.env に ZOTERO_API_KEY と ZOTERO_USER_ID を設定してください",
    "Zotero library: {n|# item|# items} ({doi} with a DOI) / {pdfs|# PDF attached|# PDFs attached} | "
    "library version {version} | synced {synced}":
        "Zotero ライブラリ: 論文等 {n} 件（DOI あり {doi} 件）/ PDF 添付 {pdfs} 件 | ライブラリ版 {version} | 同期 {synced}",
    "{name}: Zotero status of {n|# paper|# papers} ({statuses})": "{name}: {n} 件の Zotero 登録状況（{statuses}）",
    "in Zotero ({n|# PDF|# PDFs})": "登録済（PDF {n}）",
    "in Zotero (no PDF)": "登録済（PDF なし）",
    "not in Zotero": "未登録",
    "{n|# paper is|# papers are} not in Zotero": "未登録 {n} 件",
    " (add them to Zotero by hand; this command picks them up the next time it runs)":
        "（Zotero に手作業で登録してください。登録後の同期はこのコマンドで自動反映）",
    "Results for '{query}': {n|# paper|# papers}": "'{query}' の検索結果: {n} 件",
    "'{query}' → {n|# paper|# papers} ({new} new {new|candidate|candidates} added to {name})":
        "'{query}' → {n} 件（新規候補 {new} 件を {name} に登録）",
    "No paper is included yet. Include some with `priorwork include` first":
        "採用した論文がありません。先に `priorwork include` で採用してください",
    "citations of {n|# included paper|# included papers} ({direction})": "採用 {n} 本の引用関係（{direction}）",
    "Unregistered papers linked by citations to {seeds|# included paper|# included papers}: {linked} → "
    "registered the top {n} with at least {threshold|# link|# links} as candidates":
        "採用 {seeds} 本と引用関係にある未登録の論文: {linked} 本 → リンク数 {threshold} 以上の上位 {n} 件を候補に登録",
    "({n|# included paper was|# included papers were} skipped: no DOI or OpenAlex ID, or not found in OpenAlex)":
        "（DOI / OpenAlex ID が無い、または OpenAlex で見つからない採用論文 {n} 本は対象外）",
    "{total|# link|# links} (cited by the included papers {references} / citing them {citations})":
        "リンク数 {total}（採用論文が参照 {references} / 採用論文を引用 {citations}）",
    " (DOI verified with OpenAlex)": " (OpenAlex で DOI 照合済)",
    "by citations": "被引用数順",
    "in S2's order (roughly newest first)": "S2 の返却順（概ね新しい順）",
    "Papers citing {id}: {n} ({order})": "{id} を引用している論文: {n} 件（{order}）",
    "References of {id}: {n} ({order})": "{id} の参考文献: {n} 件（{order}）",
    "Basis: {basis}": "判定根拠: {basis}",

    # -- --help（cli.py の USAGE_LINES と argparse の help） ---------------------------------
    "priorwork — build literature reviews for the social sciences, in conversation with an AI agent":
        "priorwork — AI エージェントと対話しながら、社会科学の先行研究サーベイを作る",
    "Workspace": "ワークスペースの管理",
    "  init [DIR]                 set up a workspace (reports/, .priorwork/, AGENTS.md, skills, …)":
        "  init [DIR]                 ワークスペースを初期化（reports/ .priorwork/ AGENTS.md スキルなど）",
    "  sync [--force|--diff]      update AGENTS.md, the skills and ./priorwork to the engine's version":
        "  sync [--force|--diff]      AGENTS.md・スキル・./priorwork をエンジンの版に更新（手元の変更は上書きしない）",
    "  doctor [--online]          diagnose the setup (API keys, SSCI list, engine version, …)":
        "  doctor [--online]          設定（API キー・SSCI リスト・エンジンの版など）を診断",
    "  upgrade [--to X.Y.Z]       update the engine to the latest (or given) version, then sync":
        "  upgrade [--to X.Y.Z]       エンジンを最新（または指定）の版に更新して sync",
    "Surveys": "サーベイの管理",
    "  status [SURVEY]            list the surveys / progress and next steps":
        "  status [SURVEY]            サーベイ一覧 / 進捗と次にやること",
    "  new TOPIC --slug SLUG      create a survey (reports/YYYYMMDD_<slug>.md and .priorwork/surveys/*.json)":
        "  new TOPIC --slug SLUG      サーベイを作成（reports/YYYYMMDD_<slug>.md と .priorwork/surveys/*.json）",
    "  read PATH                  print the text of a manuscript (.md, .qmd, .html, .docx, .pdf, … or a folder)":
        "  read PATH                  原稿をテキストにして出す（.md・.qmd・.html・.docx・.pdf など。フォルダも可）",
    "  scope SURVEY ...           set the scope (research question, period, criteria)":
        "  scope SURVEY ...           調査範囲（RQ・期間・採否基準）を設定",
    "  archive SURVEY [--undo]    hide a survey from the list, keeping its files (e.g. one that was redone)":
        "  archive SURVEY [--undo]    サーベイを一覧から隠す（ファイルは残す。やり直した古いものなど）",
    "  list SURVEY                list the papers (numbers, decisions, SSCI)":
        "  list SURVEY                論文の一覧（番号・採否・SSCI）",
    "  include / exclude / maybe  record decisions (e.g. priorwork include SURVEY 2 5 7)":
        "  include / exclude / maybe  採否を記録（例: priorwork include SURVEY 2 5 7）",
    "  add SURVEY DOI...          register papers by DOI (included by default)":
        "  add SURVEY DOI...          DOI を指定して登録（既定で採用）",
    "  card SURVEY N [--set ...]  show or fill in the card of an included paper":
        "  card SURVEY N [--set ...]  採用論文のカードを表示・記入",
    "  render SURVEY              regenerate the managed blocks of the Markdown":
        "  render SURVEY              Markdown の管理ブロックを再生成",
    "  export SURVEY              write the report for reading (HTML / Word / Markdown)":
        "  export SURVEY              読むためのレポートを書き出す（HTML / Word / Markdown）",
    "  export SURVEY --draft      write what to add to the manuscript, with its references":
        "  export SURVEY --draft      原稿に足すものを参考文献つきで書き出す",
    "  check SURVEY               find empty fields, unregistered citations and DOI mismatches":
        "  check SURVEY               記入漏れ・未登録の引用・DOI の不整合を検査",
    "  fulltext SURVEY N          get the full text (Zotero / open-access PDF)":
        "  fulltext SURVEY N          本文テキストを取得（Zotero / OA PDF）",
    "  zotero [SURVEY]            check the Zotero link / which included papers are in Zotero":
        "  zotero [SURVEY]            Zotero 連携の確認 / 採用論文の Zotero 登録状況",
    "Finding literature": "文献の探索",
    "  search QUERY [--into SURVEY]   search (--into registers the results as candidates)":
        "  search QUERY [--into SURVEY]   検索（--into で候補として登録）",
    "  snowball SURVEY                register candidates from the citations of the included papers":
        "  snowball SURVEY                採用論文の引用関係から候補を登録",
    "  get / citations / references   paper details and citation links":
        "  get / citations / references   論文詳細・引用関係",
    "  journal NAME_OR_ISSN           the SSCI status of a journal":
        "  journal NAME_OR_ISSN           雑誌の SSCI 判定",
    "do not use the cache of API responses": "API レスポンスのキャッシュを使わない",
    "print JSON (for the VS Code extension and scripts)": "JSON で出力する（VS Code の拡張機能・スクリプト向け）",
    "number of papers (default: 10)": "件数 (default: 10)",
    "show the start of the abstract when there is no TL;DR": "TL;DR が無い論文は要旨の冒頭を表示",
    "set up a workspace": "ワークスペースを初期化",
    "the directory (default: the current workspace)": "初期化するディレクトリ（既定: 現在のワークスペース）",
    "the language of the reports, AGENTS.md and the skills (default: the display language)":
        "レポート・AGENTS.md・スキルの言語（既定: 表示の言語）",
    "update AGENTS.md, the skills and ./priorwork to the engine's version": "AGENTS.md・スキル・./priorwork をエンジンの版に更新",
    "also overwrite files changed by hand": "独自に変更されたファイルも上書きする",
    "show the differences from the engine's version without writing": "書き換えずに、エンジンの版との差分を表示する",
    "diagnose the setup": "設定を診断",
    "also check the connections to Semantic Scholar, OpenAlex and Zotero": "Semantic Scholar・OpenAlex・Zotero への接続も確認する",
    "update the engine, then sync": "エンジンを更新して sync",
    "the version to update to (default: the latest)": "更新先の版（既定: 最新）",
    "list the surveys / progress and next steps": "サーベイ一覧 / 進捗と次にやること",
    "the research question": "リサーチクエスチョン",
    "the period (e.g. 2000-2024)": "対象期間（例: 2000-2024）",
    "the fields (e.g. labour economics, sociology)": "分野（例: 労働経済学, 社会学）",
    "inclusion criteria": "採用基準",
    "exclusion criteria": "除外基準",
    "the depth of the survey (quick or full; default full)": "サーベイの深さ（quick: 簡易 / full: 本格。既定 full）",
    "create a survey": "サーベイを作成",
    "the topic (any language)": "テーマ（日本語可）",
    "an English slug for the file name (e.g. minimum_wage_employment)": "ファイル名用の英語スラッグ（例: minimum_wage_employment）",
    "the language of the report (default: the workspace's)": "レポートの言語（既定: ワークスペースの言語）",
    "set the scope": "調査範囲を設定",
    "list the papers": "論文の一覧",
    "filter (one or more)": "絞り込み（複数可）",
    "also show the start of the abstract": "要旨の冒頭も表示",
    "include": "採用",
    "exclude (--reason is required)": "除外（--reason 必須）",
    "maybe": "保留",
    "back to candidate": "候補に戻す",
    "paper numbers (without #)": "論文番号（#なし）",
    "the reason": "理由",
    "register papers by DOI or ID (included by default)": "DOI / ID を指定して登録（既定で採用）",
    "register as a candidate, not as included": "採用ではなく候補として登録",
    "show or fill in the card of an included paper": "採用論文のカードを表示・記入",
    "fields to write (evidence=unchecked|abstract|fulltext, rq, x, y, data, method, findings, limits, code, memo as the survey's discipline has them, and role for a survey with a manuscript); a new line starts the bullet points below":
        "書き込む欄（evidence=unchecked|abstract|fulltext、rq、x、y、data、method、findings、limits、code、memo のうち、そのサーベイの分野にあるもの。"
        "原稿から始めたサーベイでは role も）。改行の後ろは直下の箇条書きになる",
    "regenerate the managed blocks of the Markdown": "Markdown の管理ブロックを再生成",
    "check the survey": "サーベイを検査",
    "do not re-check the DOIs with OpenAlex": "OpenAlex での DOI 再確認をしない",
    "write the report for reading": "読むためのレポートを書き出す",
    "the format (default: html; md with --draft)": "出力形式（既定: html。--draft のときは md）",
    "where to write it (default: next to the report in reports/)": "出力先（既定: reports/ 内、レポートと同じ名前）",
    "also include each paper's abstract": "各論文の要旨も載せる",
    "write only what to add to the manuscript, with its references (a survey made with --manuscript)":
        "原稿に足すものだけを、参考文献つきで書き出す（--manuscript で作ったサーベイ）",
    "--purpose is for a survey made from a manuscript (give --manuscript)":
        "--purpose は原稿から作るサーベイのためのものです（--manuscript を指定してください）",
    "purpose: a draft of its sections 1–3": "目的: 1〜3 章の下書き",
    "purpose: advice on the manuscript": "目的: 原稿への助言",
    "What to add to the manuscript is not written yet": "原稿に足すもの（補完の一覧）がまだ書かれていません",
    "Author's marks for Priorwork: {n}": "作者の印（Priorwork への頼みごと）: {n} 件",
    "{n|# item|# items} in what to add to the manuscript {n|does|do} not say where (\"Where\": the section and the "
    "sentence quoted): {items}":
        "補完の一覧の {n} 項目に、原稿のどこに足すか（「場所」: 節と、前後の一文の引用）がありません: {items}",
    "Write the advice on the manuscript (missing literature, the direction of its citations, the argument)":
        "原稿への助言を書く（足りない先行研究・引用の向き・論の組み立て）",
    "print the text of a manuscript (.md, .qmd, .tex, .html, .docx, .pdf, … or a folder)":
        "原稿をテキストにして出す（.md・.qmd・.tex・.html・.docx・.pdf など。フォルダも可）",
    "the manuscript file, or its folder": "原稿のファイル、またはそのフォルダ",
    "write the text to a file instead": "テキストを画面ではなくファイルに書く",
    "Wrote the text of {n|# file|# files} to {path}": "{n} 個のファイルのテキストを {path} に書きました",
    "(not text: a figure or another kind of file)": "（テキストではない: 図など）",
    "Cannot read this kind of file as text: {path}": "この種類のファイルはテキストにできません: {path}",
    "Not a Word (.docx) file: {path} ({error})": "Word（.docx）のファイルではありません: {path}（{error}）",
    # 進め方（どこで止まるか）
    "where the agent stops for you (standard: after the scope and before the cards, so you can collect the papers in "
    "Zotero, the default; auto: never; manual: after every step)":
        "エージェントがどこで止まって待つか（standard: 範囲を決めたあとと、カードの記入の前（Zotero に論文を集めて"
        "もらうため）。既定。auto: 止まらない。manual: 工程ごと）",
    "the mode is one of {choices}: {mode}": "進め方は {choices} のどれかです: {mode}",
    "mode: {mode}": "進め方: {mode}",
    "(default)": "（既定）",
    "standard (stops after the scope and before the cards)": "標準（範囲を決めたあとと、カードの前で止まる）",
    "full auto": "全自動",
    "manual (stops after every step)": "手動（工程ごとに止まる）",
    "record that the user said to go on to the cards (standard mode stops before them)":
        "ユーザーがカードの記入に進んでよいと言ったことを記録する（標準の進め方はその前で止まる）",
    "Stop here and wait for the user (standard mode): show the DOIs to add to Zotero (`priorwork zotero {name} --dois`), "
    "and when the user says to go on, record it with `priorwork scope {name} --go-on` and fill in the cards":
        "ここで止まってユーザーを待つ（標準の進め方）: Zotero に入れる DOI（`priorwork zotero {name} --dois`）を示し、"
        "ユーザーが続きを頼んだら `priorwork scope {name} --go-on` で記録してカードの記入に進む",
    "Zotero is not set up, so these are the DOIs of all the papers, whether in Zotero or not":
        "Zotero の連携が設定されていないので、Zotero にあるかどうかによらず、すべての論文の DOI を出します",
    "get the full text": "本文テキストを取得",
    "the paper number": "論文番号",
    "the path of the PDF": "PDF のパスを直接指定",
    "check the Zotero link / which included papers are in Zotero": "Zotero 連携の確認 / 採用論文の Zotero 登録状況",
    "which papers (default: included only)": "対象（既定: 採用のみ）",
    "reload the whole library instead of the changes": "差分ではなくライブラリ全体を取り直す",
    "search": "検索",
    "an English query (--bulk accepts + | - \"...\")": "英語の検索クエリ（--bulk では + | - \"...\" が使える）",
    "register the results as candidates of the survey": "結果を候補としてサーベイに登録",
    "a year or a range (e.g. 2015-2024)": "出版年または範囲（例: 2015-2024）",
    "bulk search (boolean operators, most cited first)": "bulk 検索（ブール演算・被引用数の多い順に取得）",
    "citations / relevance / recent (newest first) / cpy (citations per year)":
        "citations: 被引用数 / relevance: 関連度 / recent: 新しい順 / cpy: 年あたり被引用数",
    "register candidates from the citations of the included papers": "採用論文の引用関係から候補を登録",
    "citing papers to look at per included paper (default: 50)": "採用論文 1 本あたりに見る被引用論文数 (default: 50)",
    "minimum number of links (default: 2 with three or more included papers, else 1)":
        "最低リンク数（既定: 採用 3 本以上なら 2、未満なら 1）",
    "paper details": "論文詳細",
    "papers citing this paper": "この論文を引用している論文",
    "the references of this paper": "この論文の参考文献",
    "recent: S2's order (roughly newest first) / cited: by citations (OpenAlex)":
        "recent: S2 の返却順（概ね新しい順）/ cited: 被引用数順 (OpenAlex)",
    "the SSCI status of a journal name or ISSN": "誌名 / ISSN の SSCI 判定",
    # 検索の件数・Zotero のコレクション
    "number of papers (default: 25 for a full survey, else 10)": "件数（既定: full のサーベイは 25、それ以外は 10）",
    "No hits. Bulk search takes + (AND), | (OR), - (NOT) and \"phrases\"; try fewer terms or synonyms":
        "0 件でした。bulk 検索では + (AND)・| (OR)・- (NOT)・\"フレーズ\" を使います。語を減らすか、同義語で試してください",
    "No hits. Try fewer terms, synonyms or --bulk": "0 件でした。語を減らすか、同義語か --bulk で試してください",
    "Search more: a full survey usually needs {min_q}+ queries and {min_n}+ papers "
    "(now {queries|# query|# queries}, {n|# paper|# papers})":
        "検索を足す: full のサーベイでは、{min_q} クエリ・{min_n} 本以上が目安（いまは {queries} クエリ・{n} 本）",
    "Register {n|# paper|# papers} from the Zotero collection \"{name}\" as candidates":
        "Zotero のコレクション「{name}」の {n} 本を候補に登録する",
    "  zotero SURVEY --collection NAME   link a Zotero collection (--import registers its papers, --dois lists the DOIs to add)":
        "  zotero SURVEY --collection 名前   Zotero のコレクションを結び付ける（--import で中の論文を登録、--dois で追加する DOI の一覧）",
    "Cannot read the collections (HTTP {status})": "コレクションを読めません（HTTP {status}）",
    "No Zotero collection named \"{name}\". The collections: {names}":
        "「{name}」という Zotero のコレクションはありません。コレクション: {names}",
    "More than one Zotero collection is named \"{name}\"; give the path or the key: {names}":
        "「{name}」という Zotero のコレクションが複数あります。パスかキーで指定してください: {names}",
    "(none)": "（なし）",
    "No collections in the Zotero library": "Zotero のライブラリにコレクションはありません",
    "{n|# item|# items}": "{n} 件",
    "Linked the Zotero collection \"{name}\" to {survey}": "Zotero のコレクション「{name}」を {survey} に結び付けました",
    "Unlinked the Zotero collection from {survey}": "{survey} と Zotero のコレクションの結び付きを外しました",
    "No Zotero collection is linked to {survey}. Link one with "
    "`priorwork zotero {survey} --collection \"<name>\"`":
        "{survey} に Zotero のコレクションが結び付いていません。"
        "`priorwork zotero {survey} --collection \"<名前>\"` で結び付けてください",
    "Imported from the Zotero collection: {n|# paper|# papers} ({new} new)":
        "Zotero のコレクションから取り込みました: {n} 本（新規 {new}）",
    "not imported (no DOI, or not found): {title}": "取り込めなかったもの（DOI が無い / 見つからない）: {title}",
    "collection: {name}": "コレクション: {name}",
    "in Zotero, not in the collection": "Zotero にあるがコレクションに無い",
    "To add them at once: copy the DOIs from `priorwork zotero {name} --dois` and paste them into Zotero's "
    "\"Add Item by Identifier\" (the magic wand){where}":
        "まとめて足すには: `priorwork zotero {name} --dois` の DOI をコピーし、{where}Zotero の"
        "「識別子でアイテムを追加」（魔法の杖）に貼ります",
    " with the collection \"{name}\" selected": "コレクション「{name}」を選んだ状態で",
    "{n|# paper is|# papers are} in the collection but not in the survey yet: "
    "`priorwork zotero {name} --import` registers them as candidates":
        "コレクションにあってサーベイにまだ無い論文が {n} 本あります: "
        "`priorwork zotero {name} --import` で候補に登録します",
    "list the collections of the Zotero library": "Zotero のライブラリのコレクションを一覧する",
    "link a Zotero collection (name, path or key) to the survey; \"\" unlinks it":
        "Zotero のコレクション（名前・パス・キー）をサーベイに結び付ける（\"\" で外す）",
    "register the papers of the linked collection as candidates": "結び付けたコレクションの論文を候補に登録する",
    "print only the DOIs of the papers not in Zotero (for the magic wand)":
        "Zotero に無い論文の DOI だけを出す（魔法の杖に貼る用）",

    # 監査（書いたのと別のモデル）
    "  audit SURVEY --by MODEL    record an audit by another AI model (optional; when you ask for one)":
        "  audit SURVEY --by MODEL    別の AI モデルによる監査を記録する（任意。頼んだときだけ）",
    "record an audit by an AI model other than the one that wrote the survey":
        "サーベイを書いたのと別の AI モデルによる監査を記録する",
    "the AI model writing the survey (e.g. \"Gemini 3.1 Pro\"); an audit, if you ask for one, is then by another model":
        "サーベイを書く AI モデル（例: \"Gemini 3.1 Pro\"）。監査を頼むときは、これと別のモデルで行う",
    "the model that audited it (e.g. \"Claude Opus 5.5\")": "監査したモデル（例: \"Claude Opus 5.5\"）",
    "what was checked and fixed, in one line": "確かめたこと・直したこと（1 行）",
    "Give the model that audited the survey with --by": "監査したモデルを --by で指定してください",
    "{model} wrote this survey, so it cannot audit it. Ask another model (written by: {writers})":
        "{model} はこのサーベイを書いたモデルなので、監査できません。別のモデルに頼んでください（書いたモデル: {writers}）",
    "Recorded the audit by {model}": "{model} による監査を記録しました",
    "Written by": "書いたモデル",
    "Audit": "監査",
    "Written by: {writers}": "書いたモデル: {writers}",
    "(not recorded)": "（記録なし）",
    "audited by {models}": "監査: {models}",
    "no audit (optional)": "監査なし（任意）",
    "No audit recorded. An audit is optional: when you want one, ask another AI model to audit it, and it records it "
    "with `priorwork audit {name} --by \"<model>\"`":
        "監査の記録はありません。監査は任意です。頼むときは別の AI モデルに頼み、そのモデルが "
        "`priorwork audit {name} --by \"<モデル>\"` で記録します",
    # カードと本文の検査
    "(page not checked)": "（ページ未確認）",
    "Japanese": "日本語",
    "English": "英語",
    "{n|# card is|# cards are} not written in the language of the report ({language}). "
    "Write the cards in it, keeping terms in the original in brackets: {numbers}":
        "{n} 枚のカードがレポートの言語（{language}）で書かれていません。用語の原語は括弧内に残して、"
        "レポートの言語で書いてください: {numbers}",
    "{n|# card is|# cards are} \"{fulltext}\", but no full text was fetched for {n|it|them} (`priorwork fulltext`). "
    "Read the full text, or set the level to what was actually read: {numbers}":
        "{n} 枚のカードが「{fulltext}」ですが、本文を取得した記録がありません（`priorwork fulltext`）。"
        "本文を読むか、実際に読んだものに確認レベルを直してください: {numbers}",
    "{n|# card is|# cards are} \"{fulltext}\", but the data, identification and findings give no page. "
    "Add (p. N), or \"{unchecked}\" when the full text has no page breaks: {numbers}":
        "{n} 枚のカードが「{fulltext}」ですが、データ・識別戦略・主な結果にページがありません。"
        "（p. N）を添えるか、本文にページ区切りが無ければ「{unchecked}」と書いてください: {numbers}",
    "{label}: {values} in the card {n|is|are} not in the full text. Check against the full text, or remove {n|it|them}":
        "{label}: カードの {values}（{n} 個）が本文に見つかりません。本文と突き合わせるか、消してください",
    "{label}: the card cites {pages}, which {n|is|are} not in the paper":
        "{label}: カードが引く {pages}（{n} 個）は、論文にありません",
    "The section \"{section}\" cites no paper. Base it on the included papers and cite them as Author (year)":
        "節「{section}」が論文を 1 本も引いていません。採用論文に基づいて書き、著者 (年) で引用してください",
    "The text says {n|# paper is|# papers are} included, but {included} are. Do not write the count by hand "
    "(the appendix gives it)":
        "本文では採用が {n} 本とありますが、実際は {included} 本です。本数は手で書かないでください（付録の記録にあります）",
    # Octavo のプロジェクト
    " (the collection \"{name}\")": "（コレクション「{name}」）",
    "(not there yet)": "（まだ無い）",
    "(too large to read: {size} MB)": "（大きすぎて読みません: {size} MB）",
    "Give the DOIs to register, or --cited": "登録する DOI か、--cited を指定してください",
    "Linked the Zotero collection \"{name}\" that the Octavo project uses":
        "Octavo のプロジェクトが使う Zotero のコレクション「{name}」を結び付けました",
    "Literature the manuscript cites ({bib}): {n}": "原稿が引いている文献（{bib}）: {n} 件",
    "No .bib was found for the manuscript {path}": "原稿 {path} の .bib が見つかりません",
    "No entries in {path}. Pull it from Zotero first (`octavo bib pull`)":
        "{path} に文献がありません。先に Zotero から取ってきてください（`octavo bib pull`）",
    "The Octavo project pulls its .bib from the Zotero collection \"{name}\". Set up Zotero and link the survey to it too":
        "Octavo のプロジェクトは Zotero のコレクション「{name}」から .bib を取ります。Zotero の連携を設定して、"
        "サーベイにも同じコレクションを結び付けてください",
    "The manuscript cites {n|# work|# works} in {bib} ({doi} with a DOI)":
        "原稿は {bib} の文献を {n} 件引いています（DOI があるもの {doi} 件）",
    "cited by the manuscript": "原稿が引いている文献",
    "no DOI in the .bib (search it by title): [@{key}] {title}": ".bib に DOI が無い（タイトルで検索してください）: [@{key}] {title}",
    "not registered: {doi}": "登録できませんでした: {doi}",
    "register the papers the survey's manuscript cites (the DOIs in its .bib)":
        "サーベイの原稿が引いている論文を登録する（.bib の DOI から）",
    "the .bib to take the keys from (default: the Octavo project's)": "キーを取る .bib（既定: Octavo のプロジェクトのもの）",
    "{name} has no manuscript (`priorwork scope {name} --manuscript <path>`)":
        "{name} には原稿がありません（`priorwork scope {name} --manuscript <パス>`）",
    "{n|# paper cited in the text is|# papers cited in the text are} not in {bib}, so {n|it is|they are} written as "
    "[@{prefix}<DOI>] (Octavo shows ?? until it is there). Add {n|it|them} to Zotero{where}, then run `octavo bib pull` "
    "and `octavo priorwork resolve` in the Octavo project to replace the marks by the keys (with Octavo 0.6.6 or "
    "older, export again after `octavo bib pull` instead):":
        "文章で引いた論文のうち {n} 本が {bib} に無いので、[@{prefix}<DOI>] と書きました（.bib に入るまで Octavo では ?? "
        "になります）。Zotero{where}に入れてから、Octavo のプロジェクトで `octavo bib pull` と `octavo priorwork resolve` "
        "を実行すると、印がキーに置き換わります（Octavo 0.6.6 まででは、`octavo bib pull` の後にもう一度書き出してください）:",
    "It is in the Octavo project's inbox for Priorwork (with {manifest}). Priorwork does not change the manuscript: "
    "ask the agent in the Octavo project to work it into the manuscript":
        "Octavo のプロジェクトの Priorwork の受け取り場所に置きました（添え状 {manifest} つき）。Priorwork は原稿を"
        "書き換えません。原稿への取り込みは、Octavo のプロジェクトのエージェントに頼んでください",
    # Octavo のプロジェクト（多対多）
    ", and other surveys use it too ({names})": "。ほかのサーベイ（{names}）も使っています",
    "Not an Octavo project (no octavo.config.py): {path}": "Octavo のプロジェクトではありません（octavo.config.py が無い）: {path}",
    "Octavo project: {root} | .bib: {bib} | Zotero collections: {collections}":
        "Octavo のプロジェクト: {root} | .bib: {bib} | Zotero のコレクション: {collections}",
    "Other surveys for these Octavo projects: {names}": "同じ Octavo のプロジェクトのサーベイ: {names}",
    "The Octavo project pulls its .bib from {names}{others}. Make a collection for this survey under one of them in "
    "Zotero, and link it: `priorwork zotero {survey} --collection \"<path>\"` (Octavo pulls the collections under them too)":
        "Octavo のプロジェクトは {names} から .bib を取ります{others}。Zotero でそのどれかの下にこのサーベイのコレクションを作り、"
        "結び付けてください: `priorwork zotero {survey} --collection \"<パス>\"`（Octavo はその下のコレクションの文献も取ります）",
    "The Octavo project {path} is not found. If it moved or was split, link the new {n|project|projects} with `priorwork scope {name} --octavo <path>` and remove this link with `priorwork scope {name} --unlink-octavo {path}`":
        "Octavo のプロジェクト {path} が見つかりません。移したり分けたりしたなら、新しいプロジェクトを `priorwork scope {name} --octavo <パス>` で結び付け（{n} 個でも1つずつ）、このリンクを `priorwork scope {name} --unlink-octavo {path}` で外してください",
    "The Octavo project {project} does not name its Zotero collections. To pull its .bib from the survey's (\"{ours}\"), "
    "add it in Octavo (Choose the Zotero Collection, or `octavo config set zotero_collection \"{ours}\"`)":
        "Octavo のプロジェクト {project} には Zotero のコレクションが設定されていません。サーベイのコレクション（「{ours}」）から "
        ".bib を取るには、Octavo で足してください（「Zotero のコレクションを選ぶ」、または `octavo config set zotero_collection \"{ours}\"`）",
    "The Octavo project {project} has no .bib yet ({path}). Pull it from Zotero with `octavo bib pull`":
        "Octavo のプロジェクト {project} に .bib がまだありません（{path}）。`octavo bib pull` で Zotero から取ってきてください",
    "The Octavo project {project} pulls its .bib from the Zotero collections {theirs}. Link the survey to one of them, "
    "or to a collection under one: `priorwork zotero {name} --collection \"<path>\"`":
        "Octavo のプロジェクト {project} は Zotero のコレクション {theirs} から .bib を取ります。サーベイをそのどれかか、"
        "その下のコレクションに結び付けてください: `priorwork zotero {name} --collection \"<パス>\"`",
    "The Zotero collection of the survey (\"{ours}\") is not among those the Octavo project {project} pulls its .bib from "
    "({theirs}), nor under them, so its papers will not reach the .bib. Add it in Octavo (Choose the Zotero Collection), "
    "or link the survey to one of them (`priorwork zotero {name} --collection \"<path>\"`)":
        "サーベイの Zotero のコレクション（「{ours}」）は、Octavo のプロジェクト {project} が .bib を取るコレクション（{theirs}）"
        "のどれでも、その下でもないので、論文が .bib に入りません。Octavo で足すか（「Zotero のコレクションを選ぶ」）、"
        "サーベイをそのどれかに結び付けてください（`priorwork zotero {name} --collection \"<パス>\"`）",
    "The sections on the literature (theories, methods, debates, gaps) are not written yet":
        "先行研究のまとめの節（学説・手法・論争・空白）がまだ書かれていません",
    "The text written for the Octavo project {project} cites {n|# paper|# papers} not in its .bib: {numbers}. The "
    "survey's collection is linked there, so in Octavo run `octavo bib tidy --apply` (it adds cited papers to the main "
    "collection), then `octavo bib pull`. Nothing to correct in this survey":
        "Octavo のプロジェクト {project} 用の文章が、その .bib に無い論文を {n} 本引いています: {numbers}。"
        "サーベイのコレクションはそのプロジェクトに結び付いている（zotero_linked）ので、Octavo で `octavo bib tidy --apply`"
        "（引用された論文を主のコレクションに足す）を実行してから `octavo bib pull` を実行してください。このサーベイの側で直すことはありません",
    "linked: {collections}": "結び付いたもの: {collections}",
    "The text written for the Octavo project {project} cites {n|# paper|# papers} not in its .bib: {numbers}. Add "
    "{n|it|them} to its Zotero collection, then run `octavo bib pull` in Octavo. Nothing to correct in this survey":
        "Octavo のプロジェクト {project} 用の文章が、その .bib に無い論文を {n} 本引いています: {numbers}。"
        "そのプロジェクトの Zotero のコレクションに入れてから、Octavo の側で `octavo bib pull` を実行してください。このサーベイの側で直すことはありません",
    "Write the sections on the literature for the Octavo {n|project|projects} {names}":
        "Octavo のプロジェクト（{n} 個: {names}）用に、先行研究のまとめの節を書き出す",
    "link an Octavo project that uses this survey (repeatable; a survey can serve several papers)":
        "このサーベイを使う Octavo のプロジェクトを結び付ける（繰り返せる。1 つのサーベイをいくつもの論文で使える）",
    "unlink an Octavo project": "Octavo のプロジェクトの結び付けを外す",
    "write for an Octavo project, with citations as [@key] from its .bib: the draft of the manuscript, or the sections "
    "on the literature, into the project's inbox (literature/priorwork/<survey>.md, with a .json manifest). Name the "
    "project (path or folder name) when the survey is linked to several":
        "Octavo のプロジェクト用に、引用をその .bib のキーで [@key] にして書き出す: 原稿の下書きか、先行研究のまとめの節を、"
        "プロジェクトの受け取り場所（literature/priorwork/<サーベイ>.md。添え状の .json つき）に置く。複数のプロジェクトに"
        "結び付けていれば、プロジェクト（パスかフォルダの名前）を指定する",
    "{name} is linked to several Octavo projects; name one: {projects}":
        "{name} は複数の Octavo のプロジェクトに結び付いています。どれかを指定してください: {projects}",
    "{name} is not linked to an Octavo project. Link one with `priorwork scope {name} --octavo <path>`":
        "{name} は Octavo のプロジェクトに結び付いていません。`priorwork scope {name} --octavo <パス>` で結び付けてください",
    "{name} is not linked to the Octavo project {project}. The linked ones: {projects}":
        "{name} は Octavo のプロジェクト {project} に結び付いていません。結び付いているもの: {projects}",
    "{n|# included paper is|# included papers are} not in the .bib of the Octavo project {project}: {numbers}":
        "Octavo のプロジェクト {project} の .bib に無い採用論文が {n} 本あります: {numbers}",

    # -- Zotero への書き込み（zotero --add / --undo。ZOTERO_WRITE=1 のときだけ） --------------------
    "  zotero SURVEY --add [--dry-run]   add the included papers to the linked collection (only with ZOTERO_WRITE=1; --undo takes it back)":
        "  zotero SURVEY --add [--dry-run]   採用論文を結び付けたコレクションに入れる（ZOTERO_WRITE=1 のときだけ。--undo で戻す）",
    "Add {n|# included paper|# included papers} to the Zotero collection \"{name}\" ({numbers})":
        "採用論文のうち Zotero のコレクション「{name}」に無い {n} 件（{numbers}）をコレクションに入れる",
    "Added to the Zotero collection \"{name}\":": "Zotero のコレクション「{name}」に入れました:",
    "Cannot add the items (HTTP {status}): {detail}": "アイテムを追加できません（HTTP {status}）: {detail}",
    "Cannot change the item {key} (HTTP {status}): {detail}": "アイテム {key} を書き換えられません（HTTP {status}）: {detail}",
    "Cannot read the item {key} (HTTP {status})": "アイテム {key} を読めません（HTTP {status}）",
    "Cannot read the key's permissions (HTTP {status})": "API キーの権限を読めません（HTTP {status}）",
    "Nothing to add: the papers are all in the collection \"{name}\"":
        "入れる論文はありません（すべてコレクション「{name}」にあります）",
    "Nothing to undo: Priorwork has not written to Zotero for this survey":
        "戻すものはありません（このサーベイで Priorwork は Zotero に書き込んでいません）",
    "Priorwork may not write to Zotero. To let it add the included papers to the collection, set ZOTERO_WRITE=1 in "
    ".env (on the settings page) and give the API key write access":
        "Priorwork は Zotero への書き込みを許されていません。採用論文をコレクションに入れさせるには、.env に "
        "ZOTERO_WRITE=1 を設定し（設定のページでもできます）、API キーに書き込みの権限を与えてください",
    "Stop here and wait for the user (standard mode): show what goes into the Zotero collection (`priorwork zotero "
    "{name} --add --dry-run`) and ask whether to add it; add it with `priorwork zotero {name} --add` once the user "
    "agrees, and ask the user to get the PDFs in Zotero. When the user says to go on, record it with `priorwork scope "
    "{name} --go-on` and fill in the cards":
        "ここで止まってユーザーを待つ（標準の進め方）: Zotero のコレクションに入れるもの（`priorwork zotero {name} "
        "--add --dry-run`）を示して入れてよいか聞き、了解を得たら `priorwork zotero {name} --add` で入れて、Zotero で "
        "PDF をそろえるよう頼む。ユーザーが続きを頼んだら `priorwork scope {name} --go-on` で記録し、カードを記入する",
    "The API key cannot write to the library. At https://www.zotero.org/settings/keys, edit the key and check "
    "\"Allow write access\"":
        "API キーにライブラリへの書き込みの権限がありません。https://www.zotero.org/settings/keys でキーを編集し、"
        "「Allow write access」にチェックを入れてください",
    "The item {key} is no longer in the library": "アイテム {key} はもうライブラリにありません",
    "The item {key} was changed in Zotero meanwhile; run it again": "アイテム {key} がその間に Zotero で変わりました。もう一度実行してください",
    "To add them to the collection \"{collection}\": `priorwork zotero {name} --add` (see what it does first with "
    "--dry-run; --undo takes it back)":
        "コレクション「{collection}」に入れるには: `priorwork zotero {name} --add`（先に --dry-run で何をするか見られます。"
        "--undo で戻せます）",
    "Undid what Priorwork wrote to Zotero:": "Priorwork が Zotero に書いたものを戻しました:",
    "Would add to the Zotero collection \"{name}\" (nothing written yet):":
        "Zotero のコレクション「{name}」に次のものを入れます（まだ何も書いていません）:",
    "Would undo (nothing written yet):": "次のものを戻します（まだ何も書いていません）:",
    "Writing to Zotero is not allowed (set ZOTERO_WRITE=1 in .env)":
        "Zotero への書き込みは許されていません（.env に ZOTERO_WRITE=1 を設定してください）",
    "add the included papers to the linked collection (only with ZOTERO_WRITE=1)":
        "採用論文を結び付けたコレクションに入れる（ZOTERO_WRITE=1 のときだけ）",
    "failed: {error}": "失敗: {error}",
    "kept (changed in Zotero since)": "そのまま（その後 Zotero で手が入っている）",
    "to the Zotero trash": "Zotero のごみ箱へ",
    "new item from the bibliographic data": "新規（書誌から作成）",
    "no longer in Zotero": "もう Zotero に無い",
    "rejected by Zotero": "Zotero に断られました",
    "take back what --add wrote (all, or the papers with these numbers)": "--add で書いたものを戻す（すべて、または指定した番号の論文）",
    "out of the collection": "コレクションから外す",
    "item already in the library": "ライブラリにあるアイテム",
    "to the Zotero trash, unless changed in Zotero since": "Zotero のごみ箱へ（その後 Zotero で手が入っていれば残す）",
    "with --add, --undo or --tidy-keys: show what would be done, and do nothing":
        "--add・--undo・--tidy-keys と一緒に: することを示すだけで、書き込まない",
    "drop the letter (smith2009a) from citation keys whose key without it no item uses any more, as merging duplicates "
    "leaves them (only with ZOTERO_WRITE=1; --undo puts them back)":
        "重複の統合で残った、引用キーの末尾の文字（smith2009a）を、文字の無いキーをどのアイテムも使っていなければ外す"
        "（ZOTERO_WRITE=1 のときだけ。--undo で戻す）",
    "  zotero --tidy-keys [--dry-run]    drop the letter left on citation keys after merging duplicates (--undo puts them back)":
        "  zotero --tidy-keys [--dry-run]    重複の統合で引用キーに残った末尾の文字を外す（--undo で戻す）",
    "Priorwork may not write to Zotero. To let it change the citation keys, set ZOTERO_WRITE=1 in .env (on the "
    "settings page) and give the API key write access":
        "Priorwork は Zotero に書き込めません。引用キーを書き換えるには、.env（設定のページ）で ZOTERO_WRITE=1 にし、"
        "API キーに書き込みの権限を付けてください",
    "The new items have no PDF: save each again from its web page with the Zotero Connector (data and PDF) and merge "
    "the duplicates in Zotero, then `priorwork zotero --tidy-keys` drops the letter merging leaves on the citation key":
        "新しく作ったアイテムに PDF はありません。ウェブのページから Zotero Connector で取り込み直し（書誌と PDF）、"
        "Zotero で重複を統合してから、`priorwork zotero --tidy-keys` で統合が引用キーに残した文字を外せます",
    "--all cannot be used with --pdf or --ocr; give the paper number": "--all は --pdf・--ocr と一緒には使えません。論文の番号を指定してください",
    "Full texts: {got} fetched, {failed} not found, {have} already there": "本文: {got} 本を取得、{failed} 本は見つからず、{have} 本は取得済み",
    "Give the paper number, or --all for every included paper without a full text":
        "論文の番号を指定してください（本文の無い採用論文すべてなら --all）",
    "fetch the full texts of every included paper without one (again for those not found before)":
        "本文の無い採用論文すべての本文を取る（前に見つからなかったものも取り直す）",
    "got it: {source}": "取得: {source}",
    "in parallel: up to {workers} subagents at once, {batch} papers each (skill priorwork-extract); fetch the full texts first":
        "並列で: 同時に {workers} 個までのサブエージェントに {batch} 本ずつ（スキル priorwork-extract）。先に本文をまとめて取る",
    "not found: {reason}": "見つからず: {reason}",
    "{key} is one of: {choices}": "{key} は次のどれか: {choices}",
    "Nothing to undo: Priorwork has not changed any citation key": "戻すものはありません: Priorwork は引用キーを書き換えていません",
    "No citation key to tidy: every key with a letter at the end still needs it":
        "直す引用キーはありません: 末尾に文字の付いたキーは、どれもその文字が要るものです",
    "Would put back {n|# citation key|# citation keys} (nothing written yet):":
        "{n} 件の引用キーを元に戻します（まだ何も書いていません）:",
    "Would drop the letter from {n|# citation key|# citation keys} whose key without it is free (nothing written yet):":
        "文字の無いキーが空いている {n} 件の引用キーから、末尾の文字を外します（まだ何も書いていません）:",
    "Put back {n|# citation key|# citation keys}:": "{n} 件の引用キーを元に戻しました:",
    "Changed {n|# citation key|# citation keys}:": "{n} 件の引用キーを書き換えました:",
    "Recorded in {path} (manuscripts that cite the old keys need them changed too; `priorwork zotero --tidy-keys "
    "--undo` puts them back)":
        "{path} に記録しました（古いキーで引用している原稿は、そちらも直す必要があります。"
        "`priorwork zotero --tidy-keys --undo` で元に戻せます）",
    "the citation key is now {key} in Zotero; left as it is": "Zotero で引用キーが {key} に変わっているので、触っていません",
    "may add the included papers to the survey's collection (ZOTERO_WRITE=1)":
        "採用論文をサーベイのコレクションに入れてよい（ZOTERO_WRITE=1）",
    "Zotero writing": "Zotero への書き込み",
    "The API key can write to the library": "API キーでライブラリに書き込めます",
    "#{number} {title}: registered as {year}, but the journal issue (vol. {volume}) is {issue} — {year} is probably when it came out online. Cite the issue's year: `priorwork fix {name} {number} --year {issue}`": '#{number} {title}: {year} 年で登録されていますが、掲載号（{volume} 巻）は {issue} 年です。{year} 年はオンラインで先に公開された年と思われます。掲載号の年で引いてください: `priorwork fix {name} {number} --year {issue}`',
    'Apart from a line repeated on every page, there are only {chars} characters in {pages} pages. Get a PDF with text (or run OCR on it) and give it with `--pdf <path>`': 'どのページにもある1行を除くと、{pages} ページに {chars} 字しかありません。文字のある PDF を用意し（または OCR をかけて）、`--pdf <パス>` で渡してください',
    'From the survey': '元のサーベイ',
    'Length': '字数の目安',
    "Priorwork reads your library on zotero.org (read at {when}). What you change in the Zotero app shows here once the app has synced it: press the sync button (the green arrows) in Zotero, wait until it stops, and run this again. A PDF also needs Zotero's file syncing (Settings > Sync > File Syncing, or WebDAV); until then, `priorwork fulltext SURVEY N --pdf <path>` reads it.": 'Priorwork が読むのは zotero.org のライブラリです（読んだ時刻: {when}）。Zotero のアプリでの変更は、アプリが同期してから届きます。Zotero の同期のボタン（緑の矢印）を押し、止まるのを待ってから、もう一度実行してください。PDF はファイルの同期も要ります（設定 > 同期 > ファイルの同期、または WebDAV）。それまでは `priorwork fulltext SURVEY N --pdf <パス>` で読めます。',
    'Purpose': '用途',
    'Registered {done} of {total}; they are saved. To carry on with the rest, wait a little and run:': '{total} 本のうち {done} 本を登録し、保存しました。残りは少し待ってから、次で続けてください:',
    'Say what it is for: --purpose "..." (e.g. "a lecture handout in three parts")': '用途を書いてください: --purpose "…"（例: 「3 部構成の講義資料」）',
    'Structure': '構成',
    'The derived document {file} is gone (make it again with `priorwork derive`)': '派生文書 {file} がありません（`priorwork derive` で作り直してください）',
    'The name of a derived document is lower-case letters, digits, - and _ (not {reserved}): {name}': '派生文書の名前は英小文字・数字・-・_ にしてください（{reserved} は使えません）: {name}',
    'This query gave nothing, and {name} is as it was (earlier searches are kept). Wait a little and run the same command again': 'この検索では何も取れず、{name} は前のままです（前の検索の結果は残っています）。少し待ってから、同じコマンドをもう一度実行してください',
    'Write the text here': '文章をここに書く',
    'a short text made from the survey (a lecture handout, reading notes, a summary)': 'サーベイから作る短い文章（講義資料・読書メモ・要点の整理など）',
    'about': '約',
    'about how long (characters in Japanese, words in English)': '字数の目安（日本語は文字数、英語は語数）',
    'about {n}': '約 {n}',
    'characters': '字',
    'citations in parentheses counted': '引用の括弧を含める',
    'citations in parentheses not counted': '引用の括弧を含めない',
    'cite only included papers, from cards checked against the full text; check each number and the direction of each finding against the card': '引くのは採用論文だけで、本文確認済のカードから。数値と結論の向きはカードと照合する',
    'count the citations in parentheses in the length (default: not counted)': '引用の括弧も字数に数える（既定は数えない）',
    'counted': 'を含める',
    'its name (reports/<survey>.<name>.md); leave out to list them': '名前（reports/<サーベイ>.<名前>.md）。省くと一覧',
    'its sections, separated by ; (e.g. "background; findings; open questions")': '節の見出しを ; で区切って（例: "背景; 知見; 残る問い"）',
    'not counted': 'を含めない',
    'stopped at the rate limit; {n|# more was|# more were} not tried yet': 'レート制限で止めました。残りの {n} 本はまだ試していません',
    'what it is for, e.g. "lecture handout for public administration"': '用途（例: "行政学の講義資料"）',
    'words': '語',
    '{error} → the years of the journal issues are not checked': '{error} → 掲載号の年は確かめていません',
    '{file} has no text yet': '{file} にはまだ文章がありません',
    '{file}: the citation "{cite}" is not an included paper of the survey': '{file}: 引用「{cite}」がサーベイの採用論文にありません',
    '{file}: {got} {unit}, against about {want} (citations in parentheses {rule})': '{file}: {got} {unit}（目安は約 {want}。引用の括弧{rule}）',
    '{file}: {numbers} in "{sentence}" {n|is|are} not in the card of the paper it cites (check it against the card\'s findings)': '{file}: 「{sentence}」の {numbers} が、引いた論文のカードにありません（{n} 個。カードの主な結果と照合してください）',
    '{file}: {n|# cited paper is|# cited papers are} not checked against the full text (cite from cards that are): {numbers}': '{file}: 引いた論文のうち {n} 本が本文確認済ではありません（本文確認済のカードから引いてください）: {numbers}',
    '{name} has no derived documents yet (`priorwork derive {name} NAME --purpose "..."`)': '{name} にはまだ派生文書がありません（`priorwork derive {name} 名前 --purpose "…"`）',
    '{path}: write the text between the managed blocks (the references at the end follow what you cite)': '{path}: 管理ブロックの間に文章を書いてください（末尾の参考文献は、引いた論文に合わせて作り直されます）',
    "{name} has no derived document called {derived} (`priorwork derive {name}` lists them)":
        "{name} に派生文書 {derived} はありません（`priorwork derive {name}` で一覧）",
    "write a derived document (priorwork derive) for reading: reports/<name>.<NAME>.html":
        "派生文書（priorwork derive）を読むための版で書き出す: reports/<名前>.<NAME>.html",
    "The manuscript has changed since it was read ({date}): read it again with `priorwork read {path} --for {name}` "
    "and update what it made stale":
        "原稿は読んだとき（{date}）から変わっています。`priorwork read {path} --for {name}` で読み直し、古くなったところを"
        "直してください",
    "record that the survey's agent read the manuscript as it is now (a later change is then shown in the next steps)":
        "サーベイのエージェントが今の原稿を読んだと記録する（後で原稿が変わると、次にやることに出る）",
    "{name} is not a survey made from a manuscript": "{name} は原稿から始めたサーベイではありません",

    # -- Octavo からの依頼（priorwork requests） --------------------
    "  requests [ID]              requests from Octavo (--done / --decline records the outcome)":
        "  requests [ID]              Octavo からの依頼（--done / --decline で結果を記録）",
    "Give the request: `priorwork requests <id> --done`": "依頼を指定してください: `priorwork requests <id> --done`",
    "More than one request starts with {id}": "{id} で始まる依頼が複数あります",
    "No open requests from Octavo": "Octavo からの未処理の依頼はありません",
    "No request {id}. The open ones: {ids}": "依頼 {id} はありません。未処理のもの: {ids}",
    "No requests from Octavo": "Octavo からの依頼はありません",
    "Note": "メモ",
    "Octavo project": "Octavo のプロジェクト",
    "Received": "受け取った日時",
    "Recorded the request {id} as {status}": "依頼 {id} を {status} と記録しました",
    "Survey": "サーベイ",
    "The status is one of {choices}: {status}": "状態は {choices} のいずれかです: {status}",
    "When it is done: `priorwork requests {id} --done --survey <survey>` (or --decline --note \"<why>\")":
        "終わったら: `priorwork requests {id} --done --survey <サーベイ>`（断るなら --decline --note \"<理由>\"）",
    "a note for the one who asked": "依頼した側へのメモ",
    "a request (the start of its id is enough); leave out to list them": "依頼（id の先頭だけでもよい）。省くと一覧",
    "list the closed ones too": "済んだものも出す",
    "record that the request is declined (say why with --note)": "依頼を断ったと記録する（理由は --note で）",
    "record that the request is done": "依頼が済んだと記録する",
    "requests from Octavo": "Octavo からの依頼",
    "with --done: the survey that carried it out": "--done と一緒に: 依頼を進めたサーベイ",
    "{n|# request|# requests} from Octavo waiting: `priorwork requests`": "Octavo からの依頼が {n} 件あります: `priorwork requests`",
    "Reference": "リファレンス",
    "  docs [SECTION]                 the reference for AI agents (--search WORD, --all)":
        "  docs [SECTION]                 AI エージェント向けのリファレンス（--search 言葉、--all）",
    "the reference for AI agents, section by section": "AI エージェント向けのリファレンスを節ごとに",
    "a section number (5.2) or words from its heading": "節の番号（5.2）か、見出しの言葉",
    "every section that mentions WORD": "WORD が出てくる節すべて",
    "the whole reference": "リファレンス全体",
    "the language (default: the display language)": "言語（既定は表示の言語）",
    "the reference is not installed with this priorwork": "この priorwork にはリファレンスが入っていません",
    "nothing in the reference mentions {word}": "リファレンスに {word} の出てくる所はありません",
    "./priorwork docs <number or words> shows a section (./priorwork docs 5.2, ./priorwork docs zotero); --search WORD finds a word; --all prints everything":
        "./priorwork docs <番号か言葉> で1つの節を表示します（./priorwork docs 5.2、./priorwork docs zotero）。--search 言葉 で探し、--all で全部を表示します",
    "no section called {name}: ./priorwork docs lists them": "{name} という節はありません。./priorwork docs で一覧が出ます",
    "the year is now {new}, the year of the journal issue (it came out online in {old})":
        "年を掲載号の年 {new} に直しました（オンラインでの公開は {old} 年）",
    "Give the paper number (or --issue-years for all included papers)":
        "論文の番号を指定してください（採用論文すべてなら --issue-years）",
    "Crossref did not answer, so some years were not checked. Run it again later":
        "Crossref が応答しなかったので、確かめていない年があります。しばらくしてからもう一度実行してください",
    "Every included paper already has the year of its journal issue": "採用論文の年はどれも掲載号の年です",
    "set the year of every included paper (or of the one numbered) to the year of its journal issue, as `check` suggests":
        "採用論文すべて（番号を指定すればその論文）の年を、`check` の提案どおり掲載号の年に直す",
    "with --issue-years: only show what would change": "--issue-years と一緒に: 変わるものを示すだけで、直さない",
    "To set the years of all {n} to the journal issues at once: `priorwork fix {name} --issue-years` (`--dry-run` shows them first)":
        "{n} 本の年をまとめて掲載号の年に直すには: `priorwork fix {name} --issue-years`（`--dry-run` で先に一覧を見られます）",
    "(--dry-run: nothing was changed)": "（--dry-run なので、何も変えていません）",
    "The DOI's title differs only in the subtitle: \"{title}\"": "DOI の題は副題だけが違う: \"{title}\"",
    "{label}: the DOI's title differs only in the subtitle: \"{title}\"": "{label}: DOI の題は副題だけが違います: \"{title}\"",
    " — not a sign that it points to another paper. Check that `priorwork get {doi}` gives this paper, then record it with `priorwork fix {name} {number} --confirm \"<reason>\"`":
        "（別の論文を指しているということではありません。`priorwork get {doi}` でこの論文が引けるか確かめ、`priorwork fix {name} {number} --confirm \"<理由>\"` で記録してください）",
    "{n|# warning was|# warnings were} checked by hand and recorded with the reason ({numbers}; `priorwork fix SURVEY N --confirm-warning`)":
        "{n} 件の警告は、確かめたと理由付きで記録してあるので出していません（{numbers}。`priorwork fix SURVEY N --confirm-warning`）",
    "Give part of the warning's text (e.g. the number it names)": "警告の文言の一部（警告が挙げている数値など）を指定してください",
    "Say what you checked with --reason \"...\" (an empty reason removes the record)":
        "何を確かめたかを --reason \"...\" で書いてください（空にすると記録を消します）",
    "Warning checked by hand (\"{match}\"): {reason}": "確かめた警告（\"{match}\"）: {reason}",
    "record that you checked the `check` WARN about this paper that contains TEXT (e.g. the number it names), with --reason; `check` no longer shows it":
        "この論文についての `check` の WARN のうち TEXT（警告が挙げる数値など）を含むものを、確かめたと --reason 付きで記録する。以後の `check` では出ない",
    "with --confirm-warning: what you checked (empty removes the record)": "--confirm-warning と一緒に: 何を確かめたか（空にすると記録を消す）",
    "Languages": "文献の言語",
    "the languages of the literature, when you limit them (e.g. \"English only; Japanese-language studies left out\"); the report states it":
        "文献の言語を限るときの範囲（例: \"英語のみ。日本語の文献は対象外\"）。レポートに書かれる",
    "No surveys here, only Octavo {n|project|projects} ({names}). The AGENTS.md here tells every agent session that this is a Priorwork workspace. If the repository is only for Octavo, keep the surveys in another workspace (`priorwork export --octavo` delivers them here) and remove AGENTS.md, .priorwork/ and the skills; otherwise start one with `priorwork new`":
        "ここにはサーベイが無く、Octavo のプロジェクト {n} 個（{names}）だけがあります。ここの AGENTS.md は、どのエージェントのセッションにも「ここは Priorwork のワークスペース」と伝えます。Octavo だけのリポジトリなら、サーベイは別のワークスペースに置き（`priorwork export --octavo` でここに届けられます）、AGENTS.md・.priorwork/・スキルを外してください。ここでサーベイをするなら `priorwork new` で始めてください",
    "Surveys here": "このワークスペースのサーベイ",
    "#{number}: {pages} pages, {chars} characters ({path})":
        "#{number}: {pages} ページ、{chars} 字（{path}）",
    "(no headings found; read it by pages with --pages)":
        "（見出しが見つかりません。--pages でページごとに読んでください）",
    "* Read with Docling: headings and tables are kept as Markdown":
        "※ Docling で読みました。見出しと表は Markdown のまま残っています",
    "* The references ({chars} characters) are kept apart: `--references` shows them":
        "※ 参照文献（{chars} 字）は別に分けてあります。`--references` で表示します",
    "Docling could not read the PDF ({error}); using pypdf":
        "Docling で PDF を読めなかったので（{error}）、pypdf で読みます",
    "Give pages like 5, 5-9 or 3,7-8: {spec}":
        "ページは 5・5-9・3,7-8 のように指定してください: {spec}",
    "No full text for #{number} yet. Get it first: `priorwork fulltext {name} {number}`":
        "#{number} の本文はまだありません。先に取得してください: `priorwork fulltext {name} {number}`",
    "No references section was found in the full text":
        "本文に参照文献の節は見つかりませんでした",
    "No such pages (the full text has {pages})":
        "そのページはありません（本文は {pages} ページ）",
    "Not found: {pattern}":
        "見つかりません: {pattern}",
    "PRIORWORK_PDF_ENGINE=docling, but Docling is not installed (`pip install \"priorwork[docling]\"`)":
        "PRIORWORK_PDF_ENGINE=docling ですが、Docling が入っていません（`pip install \"priorwork[docling]\"`）",
    "To read only what you need: `priorwork fulltext {name} {number} --outline`, then `--pages 5-9` or `--grep \"<words>\"`":
        "必要な所だけ読むには: `priorwork fulltext {name} {number} --outline` で目次を見て、`--pages 5-9` か `--grep \"<語>\"`",
    "Using the full text that {survey} already fetched (`--refresh` fetches it again)":
        "{survey} が取得済みの本文を使います（`--refresh` で取り直します）",
    "fetch it again, even when another survey in the workspace already has it":
        "ワークスペースのほかのサーベイが取得済みでも、取り直す",
    "show the headings and the table and figure captions of the saved full text, with their pages":
        "保存した本文の見出しと表・図の見出しを、ページとともに表示する",
    "show the lines of the saved full text with these words (a regular expression), with their pages":
        "保存した本文のうち、この語（正規表現）を含む行を、ページとともに表示する",
    "show the references section, kept apart":
        "別に分けた参照文献の節を表示する",
    "show these pages of the saved full text (e.g. 5-9 or 3,7-8)":
        "保存した本文のこのページを表示する（例: 5-9、3,7-8）",
    "with --grep: lines to show before and after (default 1)":
        "--grep と一緒に: 前後に表示する行数（既定は 1）",
    "PDF reader": "PDF の読み取り",
    "Docling (tables and headings are kept)": "Docling（表と見出しを残す）",
    "pypdf (optional: `pip install \"priorwork[docling]\"` reads tables and headings with a local model)": "pypdf（任意: `pip install \"priorwork[docling]\"` で、手元のモデルが表と見出しを読む）",
    "Another survey ({survey}) replaced this DOI with {doi}: `priorwork fix {name} {number} --id {doi}` does the same":
        "別のサーベイ（{survey}）は、この DOI を {doi} に替えました。同じようにするなら `priorwork fix {name} {number} --id {doi}`",
    "Corrections carried over from {survey}: {fields}":
        "{survey} での直しを引き継ぎました: {fields}",

    # ---- OCR（画像だけの PDF）----
    "* Added the recognised text to the paper in Zotero (an _ocr.md attachment); next time it is read from there":
        "* 文字認識した本文を Zotero のその論文に足した（_ocr.md の添付）。次からはそれを読む",
    "* The PDF is scanned page images, so this is text recognised by OCR: letters and numbers can be wrong. Check numbers against the page in the PDF":
        "* PDF がスキャンしたページの画像なので、これは文字認識（OCR）した本文。文字や数字を読み違えていることがある。数字は PDF のページでも確かめる",
    "Added the recognised text to Zotero as {file} (`priorwork zotero <survey> --undo` removes it)":
        "文字認識した本文を {file} として Zotero に足した（`priorwork zotero <サーベイ> --undo` で消せる）",
    "Cannot upload the file (HTTP {status}): {detail}": "ファイルを置けない（HTTP {status}）: {detail}",
    "Cannot write {file} ({reason}). To keep the recognised text in Zotero, the WebDAV account must be able to "
    "create files in the share (in Nextcloud, share it with Create and Edit)":
        "{file} を書けない（{reason}）。文字認識した本文を Zotero に残すには、WebDAV のアカウントが共有にファイルを"
        "作れること（Nextcloud なら、共有に「作成」と「編集」の権限を付ける）",
    "Could not add the recognised text to Zotero: {error}": "文字認識した本文を Zotero に足せなかった: {error}",
    "Text recognised (OCR) by Priorwork with {tool} from {source}. Pages are marked `=== page N ===`":
        "Priorwork が {tool} で {source} から文字認識（OCR）した本文。ページは `=== page N ===` で区切る",
    "There is no {ext} file in the ZIP": "ZIP に {ext} のファイルが無い",
    "the recognised text (_ocr.md) attached to the item": "文字認識した本文（_ocr.md）をアイテムに添付",
    "the recognised text (_ocr.md) to the Zotero trash, unless changed since": "文字認識した本文（_ocr.md）を Zotero のごみ箱へ（その後に手が入っていなければ）",
    # 手元の AI（視覚モデル）での文字認識（ai.py）
    "PRIORWORK_AI_URL must be an http:// or https:// address (for example http://localhost:11434/v1 for Ollama)":
        "PRIORWORK_AI_URL は http:// か https:// のアドレスにする（例: Ollama なら http://localhost:11434/v1）",
    "PRIORWORK_AI_URL is set but PRIORWORK_AI_MODEL is not: set the vision model to use (for example qwen2.5vl:7b)":
        "PRIORWORK_AI_URL はあるが PRIORWORK_AI_MODEL が無い: 使う視覚モデルを書く（例: qwen2.5vl:7b）",
    "could not reach the AI at {url} ({reason}); is the server running?":
        "{url} の AI につながらない（{reason}）。サーバーは動いているか",
    "the AI at {url} answered {code}: {detail}": "{url} の AI が {code} を返した: {detail}",
    "the AI at {url} did not answer in JSON": "{url} の AI の答えが JSON でない",
    "the server at {url} does not list the model {model}": "{url} のサーバーの一覧にモデル {model} が無い",
    "{model} at {url}": "{url} の {model}",
    "the AI model {model}": "AI のモデル {model}",
    "AI connection": "AI への接続",
    # -- このマシンの設定（machine.py）と Refolio による文字認識（scan.py） --
    "recognise the PDF's page images with Refolio even if it has a text layer (when the layer is garbled). ndlocr "
    "(default): NDLOCR-Lite; ai: the local AI":
        "文字の層があっても、PDF のページの画像を Refolio で読む（層が化けているとき）。ndlocr（既定）: NDLOCR-Lite、"
        "ai: 手元の AI",
    "There is no PDF to recognise ({source}). Give it with `--pdf <path>`":
        "文字認識する PDF がありません（{source}）。`--pdf <path>` で渡してください",
    "No local AI is set: set AI_URL and AI_MODEL in ~/.config/refolio/env, or use --ocr ndlocr":
        "手元の AI が設定されていません。~/.config/refolio/env に AI_URL と AI_MODEL を書くか、--ocr ndlocr を使ってください",
    "* Could not add the recognised text to Zotero, so it is only in this workspace's cache: {error}":
        "* 文字認識した本文を Zotero に足せなかったので、このワークスペースのキャッシュにだけあります: {error}",
    "The full text of {numbers} is scanned page images that were not recognised (OCR). Fetch {n|it|them} again to "
    "recognise the text with Refolio: `priorwork fulltext {name} N --refresh`":
        "{numbers}（{n} 本）の本文は、文字認識（OCR）していない画像だけのものです。取り直すと Refolio が文字を読みます: "
        "`priorwork fulltext {name} N --refresh`",
    ", or run \"Refolio: Set up\" from the VS Code Command Palette (it updates the extension's Refolio)":
        "。または、VS Code のコマンドパレットで「Refolio: セットアップ」を実行する（拡張機能の Refolio が新しくなる）",
    "Refolio {version} ({path}) is too old to read PDFs; {needed} or later is needed: {install}":
        "Refolio {version}（{path}）は古く、PDF の文字を読めません。{needed} 以降が要ります: {install}",
    "  settings                   show or change the API keys, Zotero, the local AI and the SSCI list":
        "  settings                   API キー・Zotero・手元の AI・SSCI リストの設定を表示・変更",
    "# Settings shared by Refolio, Priorwork and Octavo on this machine (KEY=value)":
        "# このマシンで Refolio・Priorwork・Octavo が共有する設定（KEY=value）",
    "Cannot be read (optional: `{install}` reads them with Refolio on this machine)":
        "読めない（任意: `{install}` で、このマシンの Refolio が読む）",
    "Moved to {path}: {names}":
        "{path} に移した: {names}",
    "Neither {path} nor .env exists. Set your API keys in the settings (VS Code: Priorwork's Settings; command line: `priorwork settings`); they are saved for the whole machine":
        "{path} も .env も無い。API キーは設定で入れる（VS Code: Priorwork の設定、コマンドライン: `priorwork settings`）。このマシン全体の設定として保存される",
    "Not moved, because {path} has another value (remove one of them on the settings page): {names}":
        "{path} に別の値があるので移さなかった（設定ページでどちらかを消す）: {names}",
    "Read with Refolio (NDLOCR-Lite if `refolio setup --ocr` was run, then the AI model {model} at {url})":
        "Refolio で読む（`refolio setup --ocr` をしていれば NDLOCR-Lite、次に AI のモデル {model}（{url}））",
    "Read with Refolio (NDLOCR-Lite, after `refolio setup --ocr`; `refolio doctor` tells whether it is installed)":
        "Refolio で読む（`refolio setup --ocr` の後の NDLOCR-Lite。入っているかは `refolio doctor` で分かる）",
    "Refolio could not read the PDF: {error}":
        "Refolio が PDF を読めなかった: {error}",
    "Refolio is not installed: {install}":
        "Refolio が入っていない: {install}",
    "Scanned PDFs":
        "スキャンした PDF",
    "Settings of this machine":
        "このマシンの設定",
    "The PDF is scanned page images; recognising the text with Refolio (OCR). This takes a few seconds a page":
        "PDF はスキャンしたページの画像なので、Refolio で文字認識（OCR）する。1 ページに数秒かかる",
    "These come from the workspace's .env and win over the machine's settings: {keys}":
        "次はワークスペースの .env の値で、このマシンの設定より優先される: {keys}",
    "This machine: {path}":
        "このマシン: {path}",
    "This workspace: {path}":
        "このワークスペース: {path}",
    "To read it, install Refolio, which recognises the text on the page images on this machine: `{install}`, then `refolio setup --ocr` (NDLOCR-Lite), or set a local AI (AI_URL and AI_MODEL in ~/.config/refolio/env). Or give a PDF with text with `--pdf <path>`":
        "読むには、ページの画像の文字をこのマシンで認識する Refolio を入れる: `{install}` の後に `refolio setup --ocr`（NDLOCR-Lite）を実行するか、手元の AI を設定する（~/.config/refolio/env の AI_URL と AI_MODEL）。または、文字のある PDF を `--pdf <path>` で渡す",
    "could not run Refolio ({reason})":
        "Refolio を動かせなかった（{reason}）",
    "exit code {code}":
        "終了コード {code}",
    "move the keys in the workspace's .env to this machine's settings (~/.config/refolio/env), shared by every workspace, Octavo and Refolio":
        "ワークスペースの .env のキーを、このマシンの設定（~/.config/refolio/env。どのワークスペースも Octavo・Refolio も使う）に移す",
    "nothing used from it":
        "使っている値は無い",
    "others can read it: chmod 600 {path}":
        "ほかの人も読める: chmod 600 {path}",
    "show or change the settings (API keys, Zotero, local AI) and the SSCI list":
        "設定（API キー・Zotero・手元の AI）と SSCI リストを表示・変更する",
    "the PDF's text layer":
        "PDF の文字層",
    "this machine":
        "このマシン",
    "{path} can be read by other users; it holds keys, so make it mode 600 (chmod 600 {path})":
        "{path} はほかの人も読める。キーが入っているので、権限を 600 にする（chmod 600 {path}）",
    "{path}: {keys}":
        "{path}: {keys}",
    "{stage}: {done} of {total}":
        "{stage}: {done} / {total}",
}
