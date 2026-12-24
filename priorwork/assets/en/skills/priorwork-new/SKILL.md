---
name: priorwork-new
description: >-
  Starts a new literature survey (social sciences, clinical research or another field): settles the scope (research question, period, criteria,
  depth), creates reports/YYYYMMDD_<slug>.md with `./priorwork new`, and runs enough searches for the depth.
  Use when a survey on a new topic is needed, or when an existing survey needs more searches.
---

# Start a new survey and search

Follow the rules in [AGENTS.md](../../../AGENTS.md).

## 1. Set the scope

Settle these from the request. For anything the request does not say, decide something sensible from the topic yourself. In standard and manual mode, show the scope once the survey is made and stop (1b below); in full auto, go on and say what you decided in your final report.

- The research question (one sentence)
- The period (e.g. 1990-2025; may be left empty)
- The fields (e.g. public administration, labour economics)
- Inclusion criteria (e.g. empirical studies, international peer-reviewed journals)
- Exclusion criteria (e.g. theory only, working papers)
- An English slug (e.g. `minimum_wage_employment`). For a redo, use the old slug (the engine numbers the version as `20261012_v2_<slug>`; do not add `_v2` yourself)
- The depth (`quick` / `full`): decide with the table in AGENTS.md, "Depth".
- The discipline: for clinical research, add `--discipline medical` (AGENTS.md, "Medical surveys"); then write the question as population, intervention or exposure, comparator and outcomes. For computer science and AI, add `--discipline cs`; for the natural sciences, engineering and other fields, `--discipline general` (AGENTS.md, "Surveys in other fields").
- The mode (`standard` / `auto` / `manual`): decide as in AGENTS.md, "Modes". If nothing says otherwise, `standard`.

```bash
./priorwork new "<topic (any language)>" --slug <slug> --by "<your model name>" --mode standard|auto|manual --depth quick|full --question "..." --years "..." --fields "..." --inclusion "..." --exclusion "..." [--languages "..."]
```

`new` makes the survey in its own folder, `worktrees/<slug>/`, on a branch named after the survey; the workspace folder stays on main. From here on, run every command for the survey from that folder (`cd worktrees/<slug>`), as AGENTS.md, "Git" says. If it says it made the survey in this folder instead (no Git, or no commit yet), stay here and `git switch -c <survey name>`.

Give your own model name with `--by` (e.g. `"Gemini 3.1 Pro"`, `"Claude Opus 5.5"`).

### 1b. Show the scope and stop (standard, manual)

Once it is made, show the research question, period, fields, inclusion and exclusion criteria and depth briefly, listing apart what you decided yourself, and wait for the answer. If the user corrects something, fix it with `./priorwork scope <survey> --question ...` and so on, then go on to 2. If they say "fine" or "go on", go on to 2.

## 2. Search

First split the topic into subtopics (concepts, populations, methods): 3–6 for full, 1–2 for quick.

For each subtopic, write 2–4 English queries and use both plain and `--bulk` searches. Do not pass `--limit` (the default fits the depth).

```bash
./priorwork search "local government outsourcing staff capacity" --into <survey>
./priorwork search '("contracting out" | outsourcing) + ("local government" | municipal) + (capacity | workforce)' --bulk --into <survey>
```

- The `--bulk` operators are `+` (AND), `|` (OR), `-` (NOT) and `"phrases"`. `AND`/`OR` are turned into them, but too many terms find nothing.
- Rerun a query that found nothing or almost nothing with fewer terms, synonyms, or without `--bulk`.
- Ideas for terms: the concept in English and its synonyms, the names of the main theories (`"transaction cost"`, …), identification strategies (`"difference-in-differences"`), countries and regions.
- Searches into a new survey leave out papers outside the social sciences (medicine or computer science only, say), judged by the S2 fields; papers with no field are kept. If a social-science topic reaches into the natural sciences or engineering, set `./priorwork scope <survey> --search-field all`.
- **In a medical survey**, each query goes to PubMed and S2. PubMed's tags work (`"heart failure"[MeSH Terms]`, `aspirin[tiab]`, `Randomized Controlled Trial[pt]`); they are removed for S2. Plain words let PubMed map them to MeSH; a phrase in quotes is searched as written, so use both. Search the drug class and the drug names, and search separately for trials and for meta-analyses. Results show the study design from PubMed.
- **In a general survey**, every field is kept, so a word used in several fields brings in papers from all of them: add a term that names the field or problem. Books and preprints are left out unless you add `--include-preprints`.
- **In a cs survey**, preprints are kept and results sort by citations, so recent work sinks: also search with `--sort recent` or `--year`. Search by the name of the method, the task and the benchmark. An acronym alone (LoRA, RAG) brings in other fields; add a word that names the topic.
- To stay within particular journals ("the major journals of the field"), add `--journal "<full name>"` for each, as the journal writes its name (e.g. `--journal "American Political Science Review" --journal "American Journal of Political Science"`). Papers in other journals are left out and the count is shown.
- Abstracts missing from the databases are filled in from Crossref. Do not exclude a paper still without one on its title and journal alone: set it to maybe and check the full text.
- If you know a well-known paper, you may register it directly with `./priorwork add <survey> <DOI>` (after checking it with `get`).

While `./priorwork status <survey>` says "Search more", add searches from angles you have not tried yet.

## 3. Next

Go on to screening (`priorwork-screen`). Only in manual mode, tell the user the number of candidates and the notable papers and wait.
