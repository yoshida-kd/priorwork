# Changelog

Priorwork's command-line tool (`priorwork` on PyPI) and this extension are
released together, under one version number.

## 0.2.8

- **Surveys in other fields.** `new --discipline general`, or **Other fields** in **New Survey**, makes
  a survey for the natural sciences, engineering and so on. Searches keep every
  field; journals are not checked against the SSCI, and a paper shows whether it is a journal article,
  a conference paper or a book; the cards ask for the question, subject and data, method, findings and
  limitations; and the report has sections on lines of research and on methods and data. Surveys in
  the social sciences and in medicine work as before.
- **Surveys in computer science and AI.** `new --discipline cs`, or **Computer science and AI** in
  **New Survey**. Conference papers and preprints count, and a preprint is marked 📝; the cards ask for
  the problem, method, data and benchmarks, what it was compared with, findings, limitations and where
  the code is; the report has sections on approaches and on benchmarks and evaluation. A paper
  presented at a conference that gives no DOIs, such as ICLR, counts as a conference paper under its
  arXiv DOI.
- **Full texts from arXiv.** When no other copy can be fetched, `fulltext` reads the arXiv version of a
  paper with an arXiv DOI.
- **Fewer false warnings about numbers.** `check` takes 1300万 and "13 million", 10月 and "October", and
  30 and "thirty" for the same number.
- **Printed page numbers.** `fulltext` and `--outline` say which printed page each PDF page is. `check`
  warns when the numbers printed on the PDF do not fit the pages registered for the paper, and gives the
  correction.
- **Writing a section.** `section SURVEY N --file PATH` replaces the text of one section of the report
  and keeps its heading and marks. Agents no longer need a script of their own for it.
- **Surnames of several words** can be corrected: `fix --authors "Audinet de Pieuchon, Nicolas"` keeps
  the whole surname.
- **Old PDFs whose text came out as character codes** (`/C67/C111…`) are turned back into letters.
  Fetch such a text again with `fulltext N --refresh`.
- The warning that cited papers are missing from an Octavo project's `.bib` says that it is corrected in
  Octavo, not in the survey.

## 0.2.7

- **A paper in Zotero under another DOI is found.** An item with the same title and year (within a
  year) counts as the same paper even when its DOI differs, such as a JSTOR DOI (10.2307/…) for a
  paper the survey has under the publisher's DOI. A preprint or working-paper DOI still counts as
  another version.
- **Cards can be filled in in parallel.** On the settings page, under "Filling in the cards", let the
  agent hand the papers, 5 at a time, to up to 4 subagents at once (and choose their model: the
  agent's own, or Sonnet). Default: one paper after another, as before. Cards are written as each
  group comes back, so a run stopped by the usage limit goes on with the empty ones. Commands that
  change a survey now lock it, so writers wait for each other.
- **`priorwork fulltext SURVEY --all`** fetches the full texts of every included paper without one,
  and tries again those not found before.
- **`priorwork zotero --tidy-keys` puts citation keys back in order.** When a paper Priorwork added
  comes in again through the Zotero Connector and the two are merged, the item kept carries
  `smith2009a` though `smith2009` is free. The command drops such letters (`--dry-run` shows them
  first; needs `ZOTERO_WRITE=1`), records old and new keys in `.priorwork/zotero-keys.json` for
  manuscripts that cite them, and `--undo` puts them back.
- **Getting the PDFs of the items Priorwork made.** `zotero --add`, the agent and the guide describe
  saving each again from its web page with the Zotero Connector and merging the duplicates, then
  tidying the citation keys.
- **The icon has transparent corners.** The Marketplace page and the website showed white
  bits outside the rounded square.

## 0.2.6

- **The recognised text can now be attached to Zotero through WebDAV.** The new attachment item
  lacked `"version": 0`, which Zotero's API needs when the key is chosen by the client, so every
  attachment through WebDAV was refused (found on the first try against a real library).
- **A WebDAV write that fails says why.** The message showed "HTTP 401/403" whatever the server
  answered (or when it could not be reached); it now shows the server's answer, and says that the
  WebDAV account must be able to create files in the share (in Nextcloud: Create and Edit).

## 0.2.5

- **An old Refolio is caught.** `priorwork doctor` used to show "Scanned PDFs" as fine whenever a
  `refolio` command was found, even one too old to have `refolio text` (such as 0.1.2b1 left on
  PATH by an older Refolio extension). It now checks the version (0.1.6 or later) and warns with
  `pip install "priorwork[ocr]"` (or, when it is the Refolio extension's, "Refolio: Set up");
  reading a scanned PDF stops with the same advice.
- **A scanned PDF with a line of text on one page only is recognised as scanned.** Pages without
  text were not counted, so a 34-page scan whose only text was the distributor's line on page 1
  ("… SAGE Social Science Collections …") looked like one page of text and was never sent to OCR.
- **`check` points to scans left unrecognised.** Included papers whose saved text is page images
  never sent to OCR (fetched before this fix) are listed, with `fulltext … --refresh` to read them.
- **`fulltext --ocr [ndlocr|ai]` forces OCR** for a PDF whose text layer is garbled.
- **A failed Zotero attachment of the recognised text is kept in the result**
  (`zotero_attachment_error`) and shown at the end of `fulltext`, not only as a passing notice.

## 0.2.4

- **Requests from Octavo can be closed from a survey's worktree.** The requests folder is the
  workspace's own (it is not in Git), so `priorwork requests` inside a worktree now reads and
  writes the main checkout's, and `requests <id> --done --survey <survey>` works there.
- **Octavo's linked collections are read.** A survey whose Zotero collection is among an Octavo
  project's `zotero_linked` is no longer reported as "not among those the project pulls its .bib
  from"; `status` shows the linked collections, and a cited paper missing from the .bib points to
  `octavo bib tidy --apply`.

## 0.2.3

- **A new icon, in green.** The icon is redrawn in the style of Octavo's and Refolio's
  (a white line drawing on a coloured square), on green #16832e: arrows going back and forth between an earlier paper and the current one; the web page uses the same green.
- **One settings file for the whole computer, shared with Octavo and Refolio.** API keys, Zotero,
  the local AI and the journal lists' paths now live in `~/.config/refolio/env` (on every OS; mode
  600, and Priorwork warns if others can read it), so they are set once for every workspace, and
  Octavo and Refolio read the same file. The settings page and `priorwork settings` write there.
  A workspace's `.env` still works and wins over it (and keeps `ZOTERO_WRITE`); the page marks the
  keys that come from it, and **Move to This Computer's Settings** (`settings --move-to-machine`)
  moves them to the shared file. `doctor` shows the file and where the values come from.
- **Scanned PDFs are read by OCR, with Refolio.** A PDF with only page images (many older papers),
  which `fulltext` refused before, is now read by Refolio, the family's PDF tool
  (`pip install "priorwork[ocr]"`, then `refolio setup --ocr`): page by page from the text layer,
  else with NDLOCR-Lite (local OCR, strong on Japanese and old prints), else with a local vision
  model (`AI_URL` and `AI_MODEL`: an OpenAI-compatible server such as Ollama, the same one Octavo
  uses). Pages go only to a server on this machine, and no API key is used. Without Refolio, the
  error says how to install it. The output and the agent's instructions warn that OCR can misread
  numbers. `doctor` says how scanned PDFs are read and checks the AI server.
- **The OCR text is kept in Zotero.** With `ZOTERO_WRITE=1` and the paper in Zotero, the recognised
  text is attached to the item as `<PDF name>_ocr.md` (tag `priorwork:ocr`; its note names what read
  it), logged with the survey's Zotero writes so that `zotero --undo` trashes it. From then on, on
  any machine, `fulltext` reads it instead of recognising the pages again. On WebDAV the file goes up
  first and the item is made only once it is there, so a read-only share leaves nothing behind.

## 0.2.2

- **Each new survey in its own folder.** `new` now makes the survey in `worktrees/<slug>/` on a
  branch named after it, from the latest main (fetched first when there is a remote), and leaves the
  workspace folder on main, so a survey never switches the branch under another session. `--here`
  makes it in the current folder as before; without Git, or before the first commit, `new` does that
  and says so. AGENTS.md and the `priorwork-new` skill follow the new steps. In VS Code, "New survey"
  offers to open the new folder in a new window. Surveys already on a branch carry on as they are.
- **Fewer tokens for full texts.** `fulltext` keeps the references section apart (about 15% of a
  paper; appendices after it stay), and the agent reads a paper by parts instead of whole:
  `fulltext SURVEY N --outline` (headings and table and figure captions, with pages), `--pages 5-9`,
  `--grep "<words>"` and `--references`, all from the saved text. The `priorwork-extract` skill reads
  this way. A full text another survey in the workspace already has is used instead of fetched again
  (`--refresh` fetches it).
- **Docling, optional.** With `pip install "priorwork[docling]"`, a local layout model (no API key)
  reads PDFs into Markdown that keeps tables and headings and drops page headers and footers, with
  the same page breaks. `PRIORWORK_PDF_ENGINE` chooses (`auto`, `docling`, `pypdf`); `doctor` shows it.
- **Corrections carry over between surveys.** A paper registered in one survey takes the corrections
  another survey in the workspace made to it with `fix` (authors, year, title, journal, pages, checked
  warnings), with a note naming that survey; a working-paper DOI another survey replaced gets a note
  with the `fix --id` to run. A survey redone from a manuscript no longer needs every year fixed again.
- **The year of the journal issue for searched papers.** `include` now sets the year of a paper with
  a volume to the year of its journal issue, as `add` already did (papers found by `search` and
  `snowball` kept the online year). `fix SURVEY --issue-years [--dry-run]` sets every included paper
  that `check` lists at once, instead of one `fix --year` each.
- **Recording a WARN you have checked.** `fix SURVEY N --confirm-warning "<part of the WARN>"
  --reason "<what you checked>"` records that a WARN about a paper was checked against the source
  and is wrong (a number the text extraction missed, say). `check` then leaves it out and says how
  many it left out; ERRORs cannot be left out.
- **Surnames with a lowercase prefix.** `check` read "ben-Aaron et al. (2017)" as "Aaron" and
  reported an unregistered citation. Names such as ben-Aaron, d'Aspremont and al-Hassan are now read
  whole, and match the paper whether the text writes ben-Aaron, Ben-Aaron or Aaron.
- **"The DOI points to another title" when only the subtitle differs.** This is now an INFO, not an
  ERROR, both in `check` and when searching. A DOI that OpenAlex does not know is a WARN that says how
  to check it (`priorwork get <DOI>`), not an ERROR: it does not mean the DOI is wrong.
- **The languages of the literature in the scope.** `new`/`scope --languages "English only;
  Japanese-language studies left out"` puts the limit in the report's scope.
- **Committing the report.** AGENTS.md now quotes the glob in `git add 'reports/<survey name>.*'`;
  unquoted, the shell also passed the gitignored `.html` and git added nothing ("paths are ignored").
- **A workspace with no surveys, only Octavo projects.** `status` and `doctor` now say so: the
  AGENTS.md there tells every agent session it is a Priorwork workspace.
- **When an Octavo project moves or is split.** The reference gives the steps (link the new
  projects, unlink the old one, export to each), and `check`'s warning about a project that is gone
  now says how to unlink it.
- **`worktree --remove` after the pull request is merged.** When GitHub deleted the branch after
  the merge, the commits were counted as "not pushed" and removal was refused. Now only commits on
  no remote branch count.

## 0.2.1

- **Notes under a card no longer pile up.** Each `render` (and each `card --set`) added the note
  "Replaced the preprint / working-paper DOI …" again, so `check` always said the Markdown did not
  match the state file. Notes repeated before are cleaned up on the next `render`.
- **Working paper and published version as one record in OpenAlex.** When OpenAlex gives the
  working paper's DOI (SSRN) for a published paper, Priorwork now takes the journal's DOI. `fix --id
  <published DOI>` no longer falls back to the SSRN DOI, a journal DOI from Semantic Scholar is no
  longer shown as "SSRN Electronic Journal", and `fix --id` says when the databases give another DOI.
- **`fix --journal` and `fix --pages`**, for a working-paper series given as the journal or a single
  page given as the range (`145-145`).
- **`check`:** pages with a letter (`p. F117`, `S117`, `E244`) count as pages; a decimal point no
  longer ends a sentence in derived documents (`0.27` was read as `27`); numbers written `10 943`, or
  run into words (`by35,000federal`), are found in the full text.
- **Surnames:** `Dal Bó` and `Di Tella` keep their particle.
- **Zotero:** the papers in the collection but not in the survey are listed, and `--import` says when
  a paper in Zotero is a paper of the survey under another DOI.

## 0.2.0

- **Medical surveys.** `new --discipline medical`, or **Medicine (clinical research)** in **New
  Survey**, makes a survey for clinical research. It searches PubMed as well as Semantic Scholar and
  records how PubMed read each query; judges journals by each paper's MEDLINE status and an optional
  SCIE list (`settings --import-scie`); leaves letters, editorials and comments out of searches; has
  cards for the clinical question, population, intervention or exposure, outcomes, study design and
  effect sizes; has its own report; and reads open full texts from PMC through Europe PMC. `add` and
  `fix --id` take `PMID:<number>`. `journal --medline` asks the NLM Catalog. It is a narrative review,
  not a systematic review, and the report says so. Surveys in the social sciences work as before.
- **One report from a manuscript.** A manuscript now gets one survey and one report, instead of a
  choice of `--purpose complete`, `draft` or `advice` (the same manuscript had been surveyed from
  scratch for each). The report holds what the manuscript lacks, what to add and where (whole sections
  if needed), the check of its citations, the literature it does not mention, its hypotheses and
  their literature, comments on the argument, and what to do first. `export --octavo` also passes the
  check and the comments to the Octavo project, as a part for the author. `--purpose` is still
  accepted and ignored for a new survey, and surveys made for one purpose carry on as they are.
- **The check of whether hypotheses came after the results is gone**, from the report, the agent's
  instructions and the guide. The literature behind each hypothesis, and the literature against it,
  are still set out.
- **Retractions.** Retracted papers (from OpenAlex, and from PubMed in medical surveys) get a ⚠️, in
  every survey. `check` gives an ERROR for an included one, which `fix --confirm` does not clear, and
  without `--offline` also finds papers retracted since they were added.
- **Several surveys at once.** `new --worktree` makes a survey in its own folder and branch under
  `worktrees/`, without touching the survey you have open, and shares the keys, journal lists, engine and
  cache. `worktree` lists them and `worktree --remove` removes one, refusing while anything is not
  committed and pushed. `status` and the sidebar show them; click one to open it in a new window.
- **Names.** Surnames keep their particles: "Drazin & Van de Ven (1985)" and "van Witteloostuijn et al.
  (2018)", where the report used to write "Ven" and "Witteloostuijn". The text may say either. A group
  author ("RECOVERY Collaborative Group") is shown whole. `fix --authors` also takes "Van de Ven,
  Andrew H.".
- **`export --octavo`** converts names with non-ASCII hyphens ("Fernández‐i‐Marín"), and it and `check`
  now name any citation left unconverted.
- **`check` says when Crossref did not answer**, so the years were not compared.
- **Titles with line breaks** no longer pile up in the card on each `render`, and are cleaned when a paper
  is registered.
- **Several PDFs for one paper.** `fulltext` reads the one that is not a working paper, and says so when
  the text it read looks like a working paper or a manuscript.
- **`zotero --add`** does not add again a paper whose duplicate item is already in the collection, does
  not record the same write twice, and says if a paper still is not in the collection afterwards.
  `--also "<collection>"` adds the papers to another collection too, such as the one an Octavo project
  pulls from.
- **Fixed: the year of the journal issue was never looked up.** Crossref rejects the request's
  `journal-issue` field on this route (HTTP 400), so `add` kept the online-first year and `check`
  could not compare the years. It now asks for `published-print`.
- **Fixed: bioRxiv and medRxiv DOIs** are recognised as preprint DOIs when a journal is named.

## 0.1.13

- **Zotero: PDFs attached while the Zotero app was syncing are no longer lost.** The library was
  read page by page and the version of the last page was kept, so attachments that arrived while it
  was being read were never read, and later reads of the changes skipped them too (only `--refresh`
  found them). Now the changes are listed by key (`format=versions`, attachments included) and
  fetched by key, and a full read that saw the library change reads the changes again. When a paper
  still has no PDF in the list, `fulltext` asks Zotero for that paper's attachments
  (`pdf_attachments(key, refresh=True)`).
- **Zotero: when the same paper is in the library twice, the one with a PDF is used.** The items
  with the same DOI (or the same title and no other DOI) are ordered: in the survey's collection,
  with a PDF, with any attachment. A notice names the duplicates, to merge in Zotero.
  `ZoteroClient.find_items()` returns them all.
- **`search --journal --sort relevance` keeps Semantic Scholar's order.** The papers added from
  OpenAlex had their ISSNs and so a higher SSCI status, and came first as a block; with `--journal`
  the results are no longer grouped by SSCI status, and each added paper goes in at its OpenAlex
  rank. The list shows where each paper was found (S2 / OpenAlex / both).

## 0.1.12

- **`search --journal` no longer misses papers that Semantic Scholar has no journal name for.**
  Semantic Scholar narrows by journal through its `venue`, which is often empty — Moynihan, Herd &
  Harvey (2014) in JPART, cited over a thousand times, did not come up. A search narrowed to journals
  now also searches OpenAlex, with the journal picked by its ID (from its name or ISSN), and adds what
  Semantic Scholar did not have; the notice says how many, and the search log records it. When
  OpenAlex fails, the Semantic Scholar results are returned as before. Without `--journal` nothing
  changes. `--journal` also takes an ISSN.
- **A preprint DOI on a journal paper is replaced with the journal version.** When Semantic Scholar
  gives a journal paper the DOI of an OSF / SocArXiv / SSRN / arXiv / NBER version (or one OpenAlex
  does not know), Priorwork looks the title up in OpenAlex and, when the journal version matches,
  takes its DOI and details, keeping the old DOI (`preprint_doi`) and a note (ℹ️). Otherwise the
  warning stays, as before.

## 0.1.11

- **The documentation, regrouped like Octavo's.** A simpler top page with a quick guide, the guide
  written for people in VS Code (no commands), and a new **reference** with every command, written for
  the agent. `./priorwork docs` prints that reference from the installed engine, section by section
  (`./priorwork docs zotero`, `./priorwork docs --search snowball`), and the workspace's `AGENTS.md`
  tells the agent to look things up there (`priorwork sync` brings it to existing workspaces).
- **Search within particular journals.** `priorwork search ... --journal
  "American Political Science Review"` (repeat it for several) keeps only
  papers in those journals. Give the journal's full name; papers that
  Semantic Scholar matched to another journal are left out, and the count is
  shown. Searches into a survey record the journals in the search log.

## 0.1.10

- **Notes for the agent when you ask it to make a survey.** After the mode, an
  optional box takes the research question, criteria, years or papers to start
  from, and adds them to the request.
- **Priorwork can put the included papers into Zotero, if you let it.** Check
  *Let Priorwork add the included papers to the survey's collection* in the
  settings (`ZOTERO_WRITE=1`) and give the API key write access. Then
  `priorwork zotero SURVEY --add` (or *Add to Zotero…* in the sidebar, which
  shows the list first) puts them into the collection linked to the survey:
  items already in the library are added to it, the rest are made from the
  bibliographic data. It never changes or deletes your items, never touches
  other collections and makes no collections. The agent follows the mode: in
  standard it shows you the list at the stop before the cards and adds it
  when you agree; in full auto it adds without stopping. `--dry-run` shows
  what it would do, and `--undo` takes back only what Priorwork wrote (items
  it made go to the trash unless you changed them since). Off by default:
  without the setting, Zotero stays read only.
- The surveys in the sidebar start collapsed; the ones you open stay open.
- **Text for Octavo goes into the project's inbox.** `export --octavo` now
  writes `literature/priorwork/<survey>.md` in the Octavo project, with a
  `.json` manifest (the survey, the kind of text, its hash, the Zotero
  collection and every cited paper with its key or DOI); before, it wrote
  `reports/<name>.<project>.octavo.md` in the Priorwork workspace. The inbox
  is the only place in an Octavo project Priorwork writes to; working the text
  into the manuscript is left to Octavo's agent (the sidebar copies a request
  for it). Papers not in the `.bib` yet are written as `[@PRIORWORK:<DOI>]`,
  so that Octavo can replace them by their keys after `octavo bib pull`
  (`octavo priorwork resolve`, in Octavo releases after 0.6.6; Octavo's side
  of the inbox, the cards and the requests comes with those releases too).
- **Fill in a manuscript in progress** (`--purpose complete`, now the default
  for a survey made from a manuscript). The report maps what each section
  lacks and lists what to add, where: "Write the section", "Insert" or "Add
  citations", each quoting the sentence it goes before or after, with the text
  in the manuscript's language. Leave `[cite]`, `[@?]` or
  `TODO(priorwork): …` in the manuscript where you want help: `priorwork read`
  lists these marks and the agent fills them in first. `check` warns about
  additions that do not say where. `draft` and `advice` stay as they were.
- **A changed manuscript is noticed.** The survey records the manuscript as it
  was read (at `new --manuscript`, and with `priorwork read PATH --for
  SURVEY`). When you change it later, the next steps and `check` say so, and
  the sidebar's button asks the agent to read it again and update what it made
  stale.
- The inbox for Octavo also gets `<survey>.cards.json`: the card of every
  included paper (its key, Author (year), evidence level and fields), for
  Octavo to show over `[@key]` in the manuscript.
- **Requests from Octavo without the clipboard.** Octavo can put a request in
  the workspace's `.priorwork/requests/`; it shows under *Requests from
  Octavo* in the sidebar, where you ask your agent to carry it out or decline
  it. `priorwork requests [ID]` lists and shows them, and `--done --survey` /
  `--decline --note` record the outcome for Octavo to read.
- **Short texts from a survey: `priorwork derive`.** Lecture handouts, reading
  notes and summaries now have a place and a procedure (skill
  `priorwork-derive`): `reports/<survey>.<name>.md`, with its purpose, target
  length (citations in parentheses counted or not) and structure recorded, and
  its references made from the papers it cites. `priorwork check` reports
  citations that are not included papers, citations from cards not checked
  against the full text, numbers in a citing sentence that are not in the card,
  and a length off the target. `priorwork export SURVEY --derived NAME` writes
  it for reading (HTML or Word).
- **Hyphenated surnames match.** "Fernández‐i‐Marín et al. (2024a)" (with the
  Unicode hyphen the database uses) and "Fernandez-i-Marin et al. (2024a)" both
  find the registered paper; before, the check took "Marin" for the surname.
- **`priorwork add` keeps what it registered when a rate limit stops it.** Each
  paper is saved as it is registered, it stops trying after the retries run out,
  and it prints the command that adds the rest. A failed search says the survey
  is unchanged and to run it again.
- **Zotero changes that have not arrived yet are explained.** Priorwork reads
  the library on zotero.org, so a change in the Zotero app shows once the app
  has synced; `priorwork zotero` and `fulltext` now say so (with when the
  library was read) where a paper or PDF looks missing.
- **A PDF with no text is not taken for the full text.** Pages that carry only
  a line repeated on every page ("Downloaded from …") count as a scanned image:
  `fulltext` fails and says to give a PDF with text, and `check` no longer asks
  to fill in a card from such a text (or from a publisher's preview).
- **The year of the journal issue, not of the online version.** Papers added by
  DOI take the issue's year from Crossref (keeping the online year), and
  `priorwork check` names included papers whose year is the online one, with
  the `fix --year` to run.

## 0.1.9

- **Modes: where the agent stops for you.** *Standard* (the new default)
  stops twice: once the scope is set, and before the paper cards, showing the
  DOIs to collect in Zotero, so that more cards are read from the PDFs. *Full
  auto* carries on to the end (the old behaviour), and *manual* stops after
  every step. Choose it in your request, in `AGENTS.local.md`, or with
  `priorwork new/scope --mode standard|auto|manual`; it is recorded in the
  survey. `priorwork status` shows the stop before the cards until
  `priorwork scope SURVEY --go-on` records that you said to go on, and the
  sidebar's step copies the DOIs and the request to carry on. **New Survey →
  Ask your agent to do it** asks for the mode too.
- **The audit by another model is optional.** `priorwork check` no longer
  warns that a survey is not audited, the next steps no longer ask for it,
  and the agent no longer asks you for one in its reports. Ask for an audit
  when you want one (`priorwork audit` still records it).
- **Start from a manuscript in any format, for a draft or for advice.**
  `priorwork read PATH` turns a manuscript (Markdown, Quarto, LaTeX, HTML such
  as Quarto's output, Word, PDF, or a folder of them) into text for the agent.
  `priorwork new --manuscript PATH --purpose advice` makes a report of advice
  on a finished manuscript: how it cites the literature (the direction of each
  cited finding, overstatements), the literature it is missing, and the
  argument, with a summary first. `--purpose draft` (the default) drafts
  sections 1–3 as before. The agent proposes what to make, which parts to
  cover and how many reports, and agrees it with you; one manuscript can have
  both reports.
- The agent names papers as "Author (year)" in its reports, not by numbers
  such as `#232`.
- The report viewer lets you select and copy text, and search the page with
  Ctrl+F.
- `priorwork zotero SURVEY --dois` works without the Zotero link (it lists
  the DOIs of all included papers).
- **Octavo.** Surveys and [Octavo](https://github.com/yoshida-kd/octavo)
  projects are many-to-many, joined through Zotero collections:
  - A manuscript in an Octavo project (another repository) is used where it
    is, recorded relative to the workspace. `priorwork read` also reads the
    project's results, tables and analyses and lists the literature the
    manuscript cites; `priorwork add SURVEY --cited` registers it from the
    `.bib`. **New Survey → Start from my manuscript** takes a paper in an
    Octavo project without copying it.
  - `priorwork scope SURVEY --octavo PATH` (repeatable; **Link to an Octavo
    Project…**) links other projects that use a survey, so a survey on a
    topic can serve several papers.
  - `priorwork export SURVEY --octavo [PROJECT]` (**Export for an Octavo
    Project…**) writes the draft of the manuscript, or the sections on the
    literature, with `[@key]` citations from that project's `.bib`
    (`reports/<name>.<project>.octavo.md`). Papers not in the `.bib` yet
    become `[@PRIORWORK:…]`, with their DOIs listed.
  - The survey is linked to the Zotero collection the Octavo project pulls its
    `.bib` from (`zotero_collection` in its settings: a name or a list). Each
    survey can use a collection under it, and `priorwork check` says, project
    by project, when the survey's collection is not among them or when its
    text cites papers missing from the `.bib`. `priorwork status` lists the
    other surveys for the same projects. (Lists of collections, and choosing
    them in Octavo's sidebar, come with the next Octavo release.)
- **Zotero collections as Zotero shows them.** Choosing the collection goes
  folder by folder: only the top folders are listed, and choosing one opens
  it ("Use this folder", "Up", and a search over all folders). A collection
  can be given by its path (`"parent / child"`, needed when a name is used
  twice), and papers in a collection under the linked one count as in it.
  The row is always under each survey (it opens the settings when Zotero is
  not set up), the list can be reloaded after you make a collection in
  Zotero, and it explains how to make one.

## 0.1.8

- **The agent works on a branch and opens a pull request.** It commits on a
  branch named after the survey at each step, pushes it, and opens a pull
  request once the report is exported; you merge it. It never merges, pushes
  to main or rewrites history, and `priorwork sync` also denies those in
  `.claude/settings.json` for Claude Code (along with allowing the Git
  commands it needs).
- Surveys on other branches, still waiting to be merged, are listed by
  `priorwork status` and in the sidebar, which also shows the branch you are
  on. A survey that is only on another branch tells you to `git switch` to it.
- `priorwork fulltext` records whether an open-access PDF is the published
  version or the author's manuscript, and says to give PDF pages for a
  manuscript.
- **`priorwork fix`** corrects a registered paper: `--id` replaces a
  working-paper DOI with the published version (the number, status and card
  stay), `--authors` / `--year` / `--title` fix details the databases got
  wrong, and `--confirm "<reason>"` clears a warning you have checked,
  keeping the reason. `priorwork add` of the published version now replaces
  an unverified working-paper DOI by itself.
- Titles that differ only by a subtitle Semantic Scholar repeated are no
  longer "a DOI pointing to another title"; all-capital author names are
  tidied ("TODD L. ALLEE" → "Todd L. Allee"); the year follows the published
  version of the DOI.
- `priorwork check` warns when the full text has far fewer pages than the
  paper (the publisher's preview), no longer takes "約30,715" for 715, and
  accepts journal pages when the database gives a wrong page range.
- `priorwork list --abstract` no longer fails.
- **Fewer off-topic candidates.** Searches into a new survey leave out papers
  whose Semantic Scholar fields lie outside the social sciences (medicine or
  computer science only, say; papers with no field are kept). Change it with
  `priorwork scope SURVEY --search-field all`, or per search with `--field`.
- **More full texts.** `priorwork fulltext` tries every location OpenAlex
  knows, open ones first, and follows the PDF link on a landing page (an
  institutional repository's, say).
- **More abstracts.** Papers with no abstract in Semantic Scholar or OpenAlex
  get the one the publisher registered with Crossref.

## 0.1.7

- `priorwork check` no longer takes the later pages of a page list on a card
  (`(p. 177, 184-190)`) for numbers missing from the full text.

## 0.1.6

- **An audit by another model.** A survey now counts as done only once a
  model other than the one that wrote it has audited it: the writer records
  itself (`priorwork new … --by "<model>"`), and the auditor records its
  audit (`priorwork audit SURVEY --by "<model>"`, refused for the model that
  wrote it). The new skill `priorwork-audit` checks every card against the
  full text, the direction of each citation, hypotheses passed off as the
  literature, and mechanical exclusions. *Ask your agent… → Audit as another
  model* copies the request, and the next steps offer it once the cards are
  filled in.
- **`priorwork check` looks harder at the cards and the text.** It warns
  about numbers on a card that are not in the full text, pages that are not
  in the paper, "full text checked" cards with no page or no full text
  fetched, cards not written in the report's language, synthesis sections
  that cite no paper, and a number of included papers written by hand that
  disagrees with the survey. Included papers not in Zotero are now a WARN.
- **A new report layout** for new surveys: the synthesis comes first
  (background, theories, methods, debates, gaps), then a separate section for
  the hypotheses of this study, then the matrix, the paper cards and the
  references. Each section says what to write. Existing reports keep their
  layout and still work.
- **Mermaid diagrams** (```` ```mermaid ````) are drawn in the exported HTML
  and in the report viewer, instead of showing as code.
- **The SSCI check no longer trusts a title alone.** When a journal's ISSN
  is known and differs from the listed one, a journal with the same title is
  "not in SSCI" (e.g. the two journals called *Public Policy and
  Administration*). Existing surveys are re-checked when rendered.
- **Redone surveys get a version right after the date**:
  `priorwork new … --slug make_or_buy` for an existing `make_or_buy` makes
  `20261012_v2_make_or_buy`, and the sidebar shows "v2". Surveys named the
  old way (`…_make_or_buy_v2`) count as versions too.
- The agent instructions now say that every included paper goes into Zotero
  (also those whose full text the agent found itself), that the list to add
  is the output of `priorwork zotero --dois` as it is, that cards are written
  in the report's language with pages, and that screening never excludes
  many papers with one recycled reason.

## 0.1.5

- **The sidebar no longer sticks at "priorwork status failed".** The cause
  was two `status` runs (one per survey) writing the Zotero cache through the
  same temporary file at once. The cache now uses a file per process, a
  Zotero problem no longer stops `status`, and the next steps retry by
  themselves once, then offer *Reload*.
- **Archive a survey** (right-click → *Archive the Survey…*, or
  `priorwork archive SURVEY`). It moves to an *Archived* group at the bottom
  of the sidebar; nothing is deleted, and it can be brought back (`--undo`).
  `priorwork status` lists the archived ones with `--archived`.
- **Surveys with the same topic are told apart** in the sidebar by name and
  date (e.g. `make_or_buy_v2`). `priorwork new` says when the topic already
  exists. Asked to redo a survey, the agent makes a new one and archives the
  old one once you say so.
- **Zotero collection in the sidebar.** Each survey has a row *Link a Zotero
  collection…*, which reads *Zotero: <collection>* once linked.
- **The agent leaves Git alone** unless you ask (it used to commit at each
  break); at the end it asks whether to commit.
- The title bar of an HTML file no longer shows Priorwork's viewer icon next
  to Live Preview's (right-click the file in the explorer instead).
- **Claude Code runs `./priorwork` without asking.** Making a workspace, and
  `priorwork sync`, add `Bash(./priorwork:*)` to `.claude/settings.json`
  (other settings are kept; other commands are still checked). Antigravity
  has no workspace settings file, so the guide explains adding `./priorwork`
  to its allow list once. The permission is only for the agent: the sidebar
  never needs it.
- **Full surveys read every included paper in the full text.** "Core papers
  only" proved too vague. A card may stay "abstract only" only when no full
  text could be found: `fulltext` now records a failed attempt, and `check`
  warns about abstract-only cards whose full text was never tried (or was
  fetched but not used) and lists the ones with no full text, so you can
  attach their PDFs in Zotero. In a survey made from a manuscript, the papers
  the draft cites must be checked in the full text.
- **A place for manuscripts.** Put a manuscript whose analysis is done, with
  its tables, in `manuscripts/<paper name>/` (the workspace gets the folder
  and a README). `--manuscript` takes the folder, and the agent reads all of
  it. **New Survey → Start from my manuscript** picks it (offering to copy one
  from outside the workspace) and copies the request for your agent.

## 0.1.4

- **Start from your manuscript.** If the data, methods and analysis of a paper
  are written, ask your agent to write its introduction, literature review and
  theory and hypotheses. It reads the manuscript, lists the claims that need
  literature (including findings that conflict with your results), searches
  and screens claim by claim, records each paper's *Role in the manuscript* on
  its card (a Role column in the matrix too), and drafts sections 1–3 in the
  language of the manuscript. A separate section records the literature
  behind each hypothesis and which results to treat as exploratory, so that
  the hypotheses are not written after the fact. The manuscript itself is
  never rewritten. New skill `priorwork-manuscript`;
  `priorwork new … --manuscript PATH`; `priorwork export SURVEY --draft`
  writes the draft with the references it cites (`reports/<name>.draft.md`).
- *Ask Your Agent…* and the next step *Write the draft* ask for the draft of
  the manuscript on a survey made from one.

## 0.1.3

- **Hand the survey to your agent.** The agent now carries a survey through to
  the exported report without stopping: it sets the scope, searches, screens
  (recording a reason for every decision, includes too), chases citations,
  fills in the cards, writes, checks and exports, then reports what it decided.
  You overturn decisions and correct cards in the sidebar; the agent follows
  them. To decide each paper yourself, ask it to go through it together with
  you (or say so in `AGENTS.local.md`).
- **No skill names to type.** Ask in plain words. The skills are renamed
  `priorwork` (the entry point) and `priorwork-new`, `priorwork-screen`,
  `priorwork-snowball`, `priorwork-extract`, `priorwork-check`; `priorwork
  sync` replaces the old `survey-*` skills.
- **New Survey → Ask your agent to do it** copies a request for a whole survey;
  *Ask Your Agent…* gains *Carry on to the end* and *Search more*. After
  copying, a button opens the chat of Claude Code, Antigravity or Copilot.
- **Full surveys search more.** `search` and `snowball` take 25 papers by
  default for a full survey (10 otherwise), and the next steps say *Search
  more* until a full survey has 6+ queries and 80+ papers. Bulk search turns
  `AND` / `OR` / `NOT` into `+` / `|` / `-` (written the other way, it found
  nothing), and a search that finds nothing says how to rephrase it.
- **View the report anywhere.** Right-click `reports/*.html` → *View the Report
  in Priorwork*, also on a server over SSH where Live Preview cannot open it.
  When the agent exports a report, a notification offers to show it.
- **Zotero collections.** Link a Zotero collection to a survey (*Link a Zotero
  Collection…*, or `priorwork zotero SURVEY --collection NAME`). "In Zotero"
  then means in that collection; papers you put in it can be registered as
  candidates (`--import`); full texts come from its PDFs first. `--dois`
  prints the DOIs to paste into Zotero's magic wand. Priorwork still never
  writes to Zotero.
- The agent no longer opens Priorwork's own files in `.venv`.
- Renamed from Prior Work to Priorwork (the display name only; the commands,
  the package and the extension ID are unchanged).

## 0.1.2

- Creating a workspace no longer stops at "the priorwork command was not
  found": the extension mistook its own error for priorwork's version, so it
  skipped setting up the workspace's `.venv`. The message, when it does
  appear, now says what to do.

## 0.1.1

- A guide and a web page: <https://yoshida-kd.github.io/priorwork/>.
- Nothing but the extension is needed to start: when Python 3.10 or later is
  not found, it offers to install uv, which downloads Python for the
  workspace's `.venv`.
- The paper page shows the card of an included paper and lets you fill it in:
  the evidence level and each field, saved with **Ctrl+S**. Changes not yet
  saved are kept while you move between papers. The comparison matrix is
  regenerated on save.
- **Settings** page (the gear in the sidebar): the API keys, Zotero and WebDAV,
  importing the SSCI list, and a connection check, without opening `.env`.
  Keys are never shown. `priorwork settings` does the same from the command
  line (`--stdin` takes the values as JSON, `--import-ssci CSV`).
- The next step *Add papers to Zotero* no longer opens a terminal: it copies
  the DOIs of the included papers missing from Zotero (to paste into Zotero's
  *Add Item by Identifier*) and reloads the library. No step opens a terminal
  any more.
- When the workspace is not on GitHub yet, the sidebar offers to publish it as
  a private repository (through VS Code's *Publish to GitHub*).
  `priorwork status --json` has a new `git` key (`repo`, `remote`).
- **Ask Your Agent…** (on a survey, on the paper page and in the next steps)
  copies a request — fill in the cards, recommend decisions, chase citations,
  write the text, check and fix — to paste into your agent's chat. Nothing is
  sent anywhere by the extension.
- `priorwork card SURVEY N [--set KEY=VALUE ...]` shows or fills in a card
  (`--json` for the extension).
- Removed `priorwork migrate` and **Move a lit Workspace to Prior Work**, with
  everything that recognised workspaces of lit (Prior Work's unpublished former
  name). No published version ever wrote that layout.
- A workspace with no `.priorwork/config.json` is now taken to be in English
  (it was Japanese). `priorwork init` always writes the setting, so only a
  workspace that lost the file is affected.
- `priorwork status --json` no longer has the `legacy` key.

## 0.1.0

First release of **Prior Work**. (It was developed as `lit` and never
published under that name; a lit workspace is recognised and
`priorwork migrate` — or **Move a lit Workspace to Prior Work** in the
extension — moves it.)

**The `priorwork` command**

- Workspaces in Git: the working report (`reports/*.md`), the state of each
  survey (`.priorwork/surveys/*.json`), and `AGENTS.md` plus skills for the
  agent, kept in step with the engine by `priorwork sync`.
- Search Semantic Scholar (by relevance, or boolean *bulk* search) with DOIs,
  journals and ISSNs verified against OpenAlex; SSCI status from Clarivate's
  list, or guessed from a built-in list of major journals.
- Numbered candidates and decisions (include / maybe / exclude with a reason)
  with their history; citation chasing (snowballing) from the included papers.
- Full texts from Zotero (local, WebDAV or Zotero storage) or open-access PDFs.
- `priorwork check`: author–year citations with no registered paper, DOIs that
  point to other titles, unfilled cards, a report out of step with its state.
- `priorwork export`: the report for reading (HTML, Word or Markdown), marked
  *Draft* until it is complete.
- English and Japanese: messages follow the display language
  (`PRIORWORK_LANG`), and each workspace has its own language for the reports,
  `AGENTS.md` and the skills.
- `--json` output for scripts and the extension.

**The VS Code extension**

- The Prior Work sidebar: surveys, next steps, and papers by decision, with
  include / maybe / exclude on each paper (several at once, too).
- A page per paper for screening, with the scope's criteria at the top, keys
  (I, M, X, U, N, J/K, O) and a move to the next unscreened paper.
- Create a workspace (with its `.venv` and the `priorwork` command), new
  survey, scope, search, snowball, add by DOI, full text, check (in the
  Problems panel), export and view, diagnose, sync, upgrade, and move a lit
  workspace.
- The sidebar follows changes made by the agent in the terminal.
- English and Japanese, following VS Code's display language.
