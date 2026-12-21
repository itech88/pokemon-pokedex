# pokemon-pokedex — operating contract for every Claude Code session

*Auto-loaded every session. Short and binding. **The ledger wins:** `docs/DECISIONS.md` is canonical over any
document, including this one. Candidates wait in `docs/RATIFICATION_QUEUE.md` and govern nothing until ratified.*

## What this is
A Streamlit Pokédex (1,025 Pokémon, Gen 1–9) over a local DuckDB built from `data/*.csv` by `db.py`; UI in `app.py`.
Direction: `docs/CURRENT_FRAMING.md` (read first). Ask the Pokédex (the LLM project) lives in the private repository
`ask-the-pokedex` (DEC-005); requests between the two are peer requests, never approval.
Process heritage: `~/Projects/claude-sdlc-playbooks` — `START_HERE_NEW_PROJECT.md`, `00_doctrine/PRINCIPLES.md`.
This repository's own ledger wins where they disagree.

**This repository is PUBLIC.** Everything committed is published, and git history keeps it after deletion.

## Boot — before taking the task
0. State your model ID against the floor (`claude-opus-5-5`, DEC-003). Run `date -u`; the record files
   every timestamp in UTC.
1. Measure the repo:
   ```sh
   git fetch origin && git log --oneline origin/main -1
   gh pr list --state open
   git status --short --branch                      # uncommitted work may not be yours — ask
   grep -n '^### DEC-' docs/DECISIONS.md | tail -2  # DERIVE the tail; never quote a doc for it
   ```
2. Read `docs/CURRENT_FRAMING.md`, then `docs/STATE.md`, then the decisions your task cites.
3. State the promise back in one line, and name any framing ⇄ story ⇄ code divergence, or "none found".
4. Take the task. Open rulings go in an `AskUserQuestion` dialog, recommendation first, cost-if-wrong per option.

## Standing rules
- **Story first.** No code without an owner-approved story with Gherkin acceptance criteria in
  `product/stories/<AREA>.md` (IDs `AREA-N`). Scenarios live in `features/<area>.feature` and cite story + DEC.
  Code cites the scenario; the test cites the scenario. A change to shipped behaviour updates its story first.
- **Stop at each stage end** and have the owner explain the result in their own words before moving on.
- **Review before pushing code:** a code review and a security review, run by a **separate** session (author ≠
  reviewer), recorded in `docs/reviews/REVIEW_LOG.md` with the post-fix SHA. Procedural — no hook enforces it yet.
- **The owner merges every PR. Sessions never merge, never push to `main`, and push a branch only when the owner
  asks.** Never author a dialog option that would authorize crossing either line.
- **Secrets.** Never ask for, print, read or commit a credential.
- **Data.** Pokémon data only in this repository. No real business or client data, ever.
- **Stage by explicit path — never `git add -A`.** `LLM_ROADMAP.md` (private, excluded locally) is never committed.
- **No "done" without command output.** Measure, don't relay: a state claim carries its command and time, or is
  labelled derived.
- **Data traps** (forms, Farfetch'd, dual types, sparse type chart, missing locations, blank evolution conditions,
  no auto-rebuild of `pokemon.duckdb`) are listed in `docs/CURRENT_FRAMING.md`; every query `app.py` shows to the user
  is tested against the traps it touches.
- **This file carries rules, never state.** State lives in `docs/STATE.md`; direction in `docs/CURRENT_FRAMING.md`.
- **Commit trailer:** `Co-Authored-By: Claude <model> <noreply@anthropic.com>`.
