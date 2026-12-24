---
name: priorwork-extract
description: >-
  Fills in the per-paper cards (RQ, X, Y, data, identification strategy, findings, limitations) of a
  survey from abstracts or full texts retrieved with `./priorwork fulltext`, then regenerates the comparison
  matrix with `./priorwork render`. Use when included papers have unfilled cards.
---

# Fill in the paper cards

Follow the rules in [AGENTS.md](../../../AGENTS.md).

## By depth

- `full`: for **every included paper**, get the full text (`./priorwork fulltext`), fill in the card from it and set the evidence level to "full text checked". Do not pick papers to read by whether they are "core". "Abstract only" is allowed only for papers whose full text `fulltext` tried and could not find (the failure is recorded, and `check` tells it apart from not trying).
  - Do not read the full text from start to end: it costs many tokens. Read it by parts, as in step 2: the outline, then the data and sample, the identification, the main results (tables) and the limitations.
- `quick`: filling in from the abstracts is fine (evidence level "abstract only").

Either way, write only what the abstract or full text says, and always update the evidence level. **Set "full text checked" only when you filled in the card from the full text you fetched with `./priorwork fulltext` and read.** A card written from the abstract is "abstract only", even if the full text is in the cache.

In a survey made from a manuscript (`priorwork-manuscript`), the papers the draft cites must be "full text checked" at any depth (`check` gives a WARN otherwise).

## In parallel (when the settings say so)

`./priorwork status <survey> --json` gives `"cards": {"workers", "model", "batch"}`. With `workers` 1 (the default), fill in the cards yourself, one after another, as below. With 2 or more, and if you can start subagents, hand the cards to them. The user may also say so for this time ("in parallel" / "one by one"), which wins over the setting.

1. Fetch the full texts first, all at once: `./priorwork fulltext <survey> --all`. It skips those already fetched and tries again those not found before, so run it again after the user adds PDFs.
2. Split the unfilled papers (`"unfilled"` in the status) into groups of `batch` papers. Run at most `workers` subagents at a time, one group each, with the model `model` names (`same`: yours).
3. Tell each subagent: the survey's name, its topic and scope (`./priorwork scope <survey>`), the numbers of its papers, to follow this skill's "By depth" and steps 2–3 (read the saved full text by parts with `--outline`, `--pages`, `--grep`; do not fetch it again), and **not to write anything**: it returns, for each paper, the values for `./priorwork card <survey> <number> --set …` (and those without a full text).
4. Write each group's cards yourself with `card --set` **as soon as it comes back**, then hand out the next group. The cards are saved as you go, so if the work stops (the usage limit, say), only the groups still out are lost: "carry on" starts again from the unfilled ones.
5. At the end, run `render` and `check`, fix what it finds, and read a few cards from each subagent against the full text, to keep the wording and the level of detail the same across cards.

Before you start (at the stop before the cards in standard mode, or in your first message), say how many papers and groups there are, and that the work runs in parallel. Parallel work uses the usage limit faster.

## Steps (one paper at a time, until every included paper is done)

1. See which papers are unfilled. If a Zotero collection is linked, start with the papers that have a PDF there.

   ```bash
   ./priorwork status <survey>
   ./priorwork zotero <survey>     # with Zotero set up, shows which papers have a PDF
   ```

2. Get the full text (the PDF in Zotero first, then an open-access version).

   ```bash
   ./priorwork fulltext <survey> <number>
   ```

   If there is none, fill in from the abstract and set the evidence level to "abstract only". In your final report, list the papers without a full text and say that attaching a PDF in Zotero would let you check them in the full text.

   If the source is "Zotero's index text (no page breaks)", do not give page numbers; write "(page not checked)".

   A scanned PDF (page images only) is read by OCR with Refolio (`refolio text`: NDLOCR-Lite, or a local vision model set in this machine's settings) when it is installed; the output says so. OCR can misread letters and numbers: give a number only where the text around it reads cleanly, and otherwise say in the card's notes that it comes from OCR text. If it cannot be read, `fulltext` fails and says how to set it up: do not install Refolio or its OCR yourself (`refolio setup --ocr` downloads about 0.5 GB) or start an AI server; list those papers in your final report and tell the user that installing Refolio (`pip install "priorwork[ocr]"`, then `refolio setup --ocr`), or setting a local vision model, would let you read them.

   **Read it by parts** rather than opening the whole file. The references are kept apart already.

   ```bash
   ./priorwork fulltext <survey> <number> --outline          # headings and table/figure captions, with pages
   ./priorwork fulltext <survey> <number> --pages 5-9        # the pages you need (data, method, results)
   ./priorwork fulltext <survey> <number> --grep "N =|sample|Table 3"   # where a number or word appears
   ```

   Start from the outline and the abstract; read the pages for the data and sample, the identification, the main results and the limitations; use `--grep` to find a number or a table. Read further pages only when a field is still unclear. A paper read this way is still "full text checked": what counts is that the card comes from the full text, with pages. A text with no page breaks has no outline by page: use `--grep`, or read the file.

   - If it says "The PDF has only N pages", the full text is incomplete (perhaps the publisher's preview). Do not fill the card from it; set it to abstract only, and ask in your report for the whole PDF in Zotero.
   - Give pages as the journal prints them on each page of the PDF. `fulltext` and `--outline` say which printed page a PDF page is ("Printed page numbers: …") when they can read it; do not work it out yourself then. For a text without journal pages (an author's accepted manuscript or a working-paper version), give the PDF page (the N of `=== page N ===`) and write in the memo "pages are those of the accepted-manuscript PDF".

3. In the section "The papers" of the survey Markdown, rewrite only the fields of that paper's card (under `<!-- paper: ... -->`), or use `./priorwork card <survey> <number> --set rq=... evidence=fulltext`.
   - **Write in the language of the report.** Summarise in your own words rather than copying the abstract; keep terms in the original in brackets.
   - The heading, the `Source` line and the `⚠️` lines are generated; do not touch them.
   - On the line itself (`**RQ**: ` and so on), write a short summary (one sentence) for the matrix. Add details as `  - ` bullet points right below it.
   - Write only what the text says. Give $N$, estimates and periods as written, with the page, like `(p. 12)`. On a card checked against the full text, the data, identification and main findings always carry a page (or "(page not checked)" when the full text has no page breaks).
   - For the identification, write the method the paper actually uses (never DID for a paper that does not use it). If unclear, "not reported".
   - For the main findings, keep the direction of the result (rises / falls, does / does not) exactly as the paper states it.
   - If something is not there, write "not reported". Never fill it in by guessing.
   - Do not name another paper or a data source on a card in the form Author (year) (`check` takes it for an unregistered citation and gives an ERROR). Write "Franchino's 2004 data" instead.
   - Update `**Evidence**` to "full text checked" or "abstract only".
   - If the full text shows that a paper is out of scope, do not fill in its card; exclude it with `./priorwork exclude` and a reason.

4. Every few papers, update the matrix and check. `check` gives a WARN for numbers not in the full text, pages not in the paper, cards without pages and cards not in the report's language. Fix them against the full text.

   ```bash
   ./priorwork render <survey>
   ./priorwork check <survey> --offline
   ```

Only in manual mode, report the key points (identification strategy, main findings) every 2–3 papers, naming the papers as Author (year), and check whether to go on.

## In a medical survey

The card has the same structure with clinical fields. `./priorwork card <survey> <number> --set ...` keeps the same keys: `rq` (clinical question), `data` (population and setting), `x` (intervention or exposure, and comparator), `y` (outcomes), `method` (study design), `findings`, `limits`.

- `data`: who, how many in each arm, where, and the follow-up.
- `y`: the primary outcome first, marked as such; say when an outcome is a surrogate or a composite.
- `method`: the design as the paper states it (randomised and blinded or not, cohort, case-control, …). Do not call an observational study a trial.
- `findings`: for each main outcome, the effect size with its 95% CI and the time point, as reported, with the page. Include the harms the paper reports. Copy numbers exactly; do not calculate new ones.
- `limits`: what the authors state, plus funding by the manufacturer if the paper declares it.
- A full text from PMC (`europepmc:…`) has no page breaks: write "(page not checked)", as for Zotero's index text.

## In a general survey (other fields)

The keys are `rq` (question), `data` (subject / data), `method`, `findings` and `limits`; there is no `x` or `y`.

- `data`: what was studied or measured (material, organism, system, data set, benchmark), and how much of it.
- `method`: the experiment, model, algorithm, proof or observation the paper itself uses, and what it is compared with.
- `findings`: the main results with the unit, measure and conditions as reported, and the page. For a theoretical paper, the result it proves and its assumptions.
- `limits`: what the authors state, including the conditions the results hold under.

## In a cs survey (computer science and AI)

The keys are `rq` (problem), `method`, `data` (data / benchmarks), `x` (compared with), `findings`, `limits` and `code`; there is no `y`.

- `method`: the idea in one sentence, then what is new against earlier work.
- `data`: the data sets and benchmarks, with sizes and splits as the paper gives them.
- `x`: the baselines, and whether the authors ran them or copied their numbers.
- `findings`: the main scores with the benchmark, metric and model size, and the page; then what the ablations show. Say when an improvement comes without repeated runs or error bars.
- `limits`: what the authors state, and compute or data others could not obtain if the paper says so.
- `code`: the address given in the paper, or "not reported". Do not search for one or guess it. On a card written from the abstract, leave it empty unless the abstract gives it (`check` allows that).
- The full text may be the arXiv version of a paper published elsewhere: give the pages of that PDF and say so in the notes.
