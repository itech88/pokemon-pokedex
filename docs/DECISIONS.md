# pokemon-pokedex — Decision Ledger

*The canonical record of **why**. Numbered, append-in-spirit, authoritative over every other document in this
repository, including `CLAUDE.md`. Candidates live in `docs/RATIFICATION_QUEUE.md` until the owner ratifies; only
then are they folded in here.*

> **Derive the tail and the next free number with a command, never from a quoted line:**
> `grep -n '^### DEC-' docs/DECISIONS.md | tail -2`
> **Never read the whole file at boot** — read the tail plus every decision your task cites.
> **Write rules, not measurements.** State lives in `docs/STATE.md`.

---

### DEC-001 — Every fact in an answer comes from our code; Claude only chooses the function and explains *(RATIFIED 2026-12-18 · SUPERSEDED 2026-12-21 by DEC-005)*

**Status:** RATIFIED (owner, 2026-12-18 ~23:3x–23:58Z, first-hand in the orchestrating SA's dialog, "Ratify as written (Recommended)"). Drafted by the orchestrating SA, 2026-12-18, from the owner's private roadmap (Goal, Stages 2–4).

**The problem.** A model asked about Pokémon will answer from memory, confidently, including where this database
differs or is silent (alternate forms, dual-type damage, blank evolution conditions, missing locations). An
assistant whose answers cannot be traced to a query cannot be checked, and a demo that cannot be checked proves
nothing to a reader.

**The decision.**
1. Every fact and number in an answer comes from a function result or from the user's question. Nothing else.
2. The functions are fixed, named, read-only and parameterized. User values are query parameters, never pasted into
   SQL text. Sort columns come from a fixed allow-list. Results are size-limited JSON and report the total match
   count, so a limited list is never presented as complete. **There is no function that runs arbitrary SQL.**
3. When the data has no answer, the assistant says so and supplies none from the model's own knowledge.
4. The assistant declines questions that are not about the Pokédex.
5. When the Claude API is unavailable or no credential is present, chat says so and the rest of the Pokédex works.
6. Quality is claimed only from measured eval results: owner-written questions, a pass mark set before the first
   scored run, and a held-back final check set run once. Scores are reported as measured, failures included.

**What this is NOT.** Not a claim that answers are correct — that waits on clause 6. Not model training, not
document search (RAG), not a general chatbot. Not other projects.

**Effectivity.** Nothing is in force in code yet — no assistant exists. Clauses 1–5 become testable in Stages 2–3;
clause 6 in Stage 4.

**Rules out:** a free-form SQL tool; answering from model memory. **Depends on:** —. **Unblocks:** story ASK-1.

> **SUPERSEDED by DEC-005 (2026-12-21).** Ask the Pokédex and this promise moved to the private repository
> `ask-the-pokedex`, whose ledger carries it forward. Kept here as history.

> **Annotation — reworded before first publication (2026-12-21, owner ruling "Neutralize before commit", first-hand
> in the Pokédex Orch SA dialog, answered by 03:24:28Z).** Personal references were replaced with neutral words before
> this ledger was first committed to the public repository. Meaning unchanged.

---

### DEC-002 — The owner merges every PR; a merge deploys nothing; committed means published *(RATIFIED 2026-12-18)*

**Status:** RATIFIED (owner, 2026-12-18 ~23:3x–23:58Z, first-hand in the orchestrating SA's dialog, "Ratify as written (Recommended)"). Drafted by the orchestrating SA, 2026-12-18. Clause 3 rests on the owner's ruling made
between 2026-12-17 22:57Z and 2026-12-18 ~01:3xZ (first-hand, SA dialog, "Not deployed").

**The problem.** No written merge policy exists, and the repository is public (`gh repo view` → `PUBLIC`,
2026-12-17). Without a policy, who may merge, what a merge triggers, and what may be committed are each decided
from memory.

**The decision.**
1. **The owner merges every PR.** The orchestrating SA opens PRs. No session merges, pushes to `main`, or authors a
   dialog option that would authorize either.
2. A session pushes a feature branch only when the owner asks.
3. **A merge to `main` deploys nothing** — the app runs locally only. Any deployment is its own decision first, and
   a public chat page needs: chat off when no credential is present, a passcode, a per-visitor limit and a spending
   limit.
4. **Committed means published.** Commit code, tests, stories, scenarios and process documents. Never commit
   `LLM_ROADMAP.md`, credentials, personal details, or business data. Stage by explicit path.
5. One unit of work per branch, cut from an up-to-date `main`. The documentation a change needs rides in the same PR.
6. Before any push that changes code: a code review and a security review by a separate session, recorded in
   `docs/reviews/REVIEW_LOG.md` with the post-fix SHA.

**What this is NOT.** Not permission to deploy. Clause 6 is procedural — no hook blocks an unreviewed push yet; a
green push does not prove a review ran unless the log row exists.

**Effectivity.** Clauses 1–5 in force on ratification. Clause 6 in force on ratification, procedurally;
`docs/reviews/REVIEW_LOG.md` is created with the first review (Rung 2).

**Rules out:** agent merges; deploy-on-merge without a decision. **Depends on:** —. **Unblocks:** the first PR.

> **Annotation (a) to DEC-002 — clause 1 reads "each lane's SA opens PRs for its own lane's files" *(RATIFIED
> 2026-12-20 via DEC-004 clause 6)*.** Everything else in DEC-002 stands exactly as ratified.

> **Annotation (b) to DEC-002 — with one lane left in this repository, clause 1's "orchestrating SA" is the Pokédex
> Orch SA *(2026-12-21, via DEC-005 clause 4; DEC-004 clause 6 is superseded)*.** Annotation (a) is history.

> **Annotation (c) to DEC-002 — clause 6's "separate session" means a separately opened session; a subagent started by
> the author does not satisfy it.** Ruled on the POKEDEX-1/2 review by the owner, 2026-12-21, answered by 03:50:28Z, first-hand in the Pokédex Orch SA [9b56bb] dialog, "Require a separate session
> (Recommended)".

---

### DEC-003 — Seed+ process, one SA session, stories and scenarios at protocol paths, the owner writes the SQL *(RATIFIED 2026-12-18)*

**Status:** RATIFIED (owner, 2026-12-18 ~23:3x–23:58Z, first-hand in the orchestrating SA's dialog, "Ratify as written (Recommended)"). Drafted by the orchestrating SA, 2026-12-18, folding three owner rulings made 2026-12-17
~22:33–22:56Z (first-hand, SA dialog): sizing — "Seed+, solo SA (Recommended)"; public repo — "Public process,
private roadmap (Recommended)"; story paths — "Protocol paths (Recommended)".

**The problem.** The project serves two goals — a working assistant and the owner's own LLM engineering skill. A
process too heavy starves the second; an agent that writes everything defeats it.

**The decision.**
1. **Seed+ tier:** `CLAUDE.md`, this ledger and queue, `docs/CURRENT_FRAMING.md`, `docs/STATE.md`, a review log, and
   a one-command test gate (Stage 0). Any further control is added only after a class of failure has fired.
2. **One orchestrating SA session.** The owner approves stories and ratifies decisions. Reviews run in a separate,
   fresh session — author ≠ reviewer.
3. **The chain:** stories in `product/stories/<AREA>.md` (IDs `AREA-N`, Gherkin acceptance criteria) → scenarios in
   `features/<area>.feature` citing story + DEC → code citing the scenario → tests citing the scenario.
4. **Who writes what:** the owner writes the SQL inside every tool function, the eval questions and their answers,
   and the pass mark. The SA drafts stories and scenarios, writes the surrounding code and harness, and reviews the
   owner's SQL by explaining problems, never rewriting it. The README states plainly which parts each wrote.
5. Every run that calls the Claude API is asked for first, with its expected cost. No API key ever enters a chat.
6. Session model floor: `claude-opus-5-5`.

**What this is NOT.** Not a ban on adding controls — only on adding them before they are needed. Not a judgement
that the owner's SQL must pass unreviewed.

**Effectivity.** Clauses 2–6 in force on ratification. Clause 1's gate lands in Stage 0; no guard yet checks that
citations resolve — added only if a broken citation is found.

**Rules out:** builder lanes and a PM lane for now; `docs/stories/`. **Depends on:** DEC-002. **Unblocks:** POKEDEX-1,
ASK-1.

> **Annotation (a) to DEC-003 — clause 2's single SA session is replaced by two SA lanes *(RATIFIED 2026-12-20 via
> DEC-004)*.** Author ≠ reviewer, the chain, who-writes-what and the model floor stand exactly as ratified. The
> "Rules out" line no longer rules out a second SA lane; builder and PM lanes stay ruled out.

> **Annotation (b) to DEC-003 — in this repository the Pokédex Orch SA writes the app's SQL.** Clause 4's "the owner
> writes the SQL inside every tool function" went to `ask-the-pokedex` with those functions (DEC-005) and is unchanged
> there. App SQL is written under approved stories, with tests and review. Ruled by the owner, 2026-12-21, answered by 03:50:28Z, first-hand in the Pokédex Orch SA [9b56bb] dialog, "I (the SA) write it
> (Recommended)".

---

### DEC-004 — Two SA lanes: the Pokédex lane and the LLM lane *(RATIFIED 2026-12-20 · SUPERSEDED 2026-12-21 by DEC-005 except clauses 9–10)*

**Status:** RATIFIED (owner, 2026-12-20 ~00:5xZ (answered by 00:59:43Z), first-hand in the LLM Project Orch SA [8a05d3] dialog, "Ratify as written (Recommended)"). Drafting authorized by the owner 2026-12-20 ~00:47Z in the Pokédex Orch SA's dialog (secondhand to this lane). Drafted by the Pokédex Orch SA.

**The problem.** The owner has named two orchestrating SA sessions — a **Pokédex Orch SA** (the browser GUI) and an
**LLM Project Orch SA** (Ask the Pokédex). DEC-003 clause 2 says "One orchestrating SA session". Until the ledger
says otherwise, every session boots into "one SA" and the split is lost.

**The decision.**
1. Two SA lanes replace DEC-003 clause 2's single session. Reviews still run in a separate, fresh session.
2. **Pokédex lane** owns `app.py`, `db.py`, `data/`, `pokemon.duckdb` build, `test_ui.py`, `product/stories/POKEDEX.md`,
   `features/pokedex.feature`, and the run health of the GUI.
3. **LLM lane** owns the `ASK` area: tool functions, the assistant, `pages/`, the MCP server, evals.
4. A change in one lane's files requested by the other lane is a **request**, never approval. The Pokédex lane has the
   technical final say (accept, amend, or veto) on any change to the Pokédex product, the LLM lane on the ASK area.
   Both may read anything in this repository.
5. Shared process files (`CLAUDE.md`, this ledger and queue, `docs/CURRENT_FRAMING.md`, `docs/STATE.md`) — either lane
   may draft; neither overwrites the other's rows. Until the Rung 1 docs PR merges, the LLM lane's worktree holds the
   working copy of the shared process files, except this queue while DEC-004 is open (the Pokédex lane's copy).
6. **PRs.** Each lane's SA opens PRs for its own lane's files. A PR that touches the other lane's files cites that
   lane's written acceptance in the PR body.
7. **Cross-lane files.** `data/` and `db.py` changes the ASK area needs are requested by the LLM lane and made, or
   accepted in writing, by the Pokédex lane. `requirements*.txt` is shared: either lane may add a pin and names it in
   its PR; a change to a pin the GUI already uses (streamlit, duckdb, pandas, playwright, pytest) needs the Pokédex
   lane's acceptance, with the UI suite passing on the new pin.
8. **Schema contract.** The LLM lane reads `pokemon.duckdb` read-only and never writes to it. The Pokédex lane tells
   the LLM lane before renaming, dropping, or changing the meaning of a table, view or column.
9. **Worktrees.** Each lane works in its own `git worktree`; neither lane edits files in the other's worktree.
10. Unchanged: the owner approves stories, ratifies decisions, and merges every PR (DEC-002, DEC-003).

**What this is NOT.** Not builder lanes or a PM lane (still ruled out). Not authority for either SA to approve
stories, ratify, push or merge.

**Charter check.** Against `docs/CURRENT_FRAMING.md`: no change to the promise or release scope; amends DEC-003
clause 2 and its "Rules out" line. Document corrections on ratification (`PENDING-DOCS` until landed):
`docs/CURRENT_FRAMING.md` DEC-003 row ("solo SA"); DEC-002 clause 1 ("The orchestrating SA opens PRs" — read as
"either lane's SA, for its own lane"); `CLAUDE.md` gains a one-line lane rule. **All three landed with ratification, 2026-12-20.**

**Drafting history.** Clauses 5 (second sentence) to 9 fold the LLM Project Orch SA's amendments (a)–(e), sent
2026-12-20 ~00:5xZ as a peer request. Clause 7 was tightened by the Pokédex Orch SA: GUI pins need acceptance.

**Amends:** DEC-003 clause 2. **Depends on:** DEC-002, DEC-003.

> **SUPERSEDED by DEC-005 (2026-12-21) except clause 9 (worktrees) and clause 10.** Cross-repository requests
> between `ask-the-pokedex` and `pokemon-pokedex` are peer requests, never approval.

---

### DEC-005 — Ask the Pokédex moves to its own private repository with its own copy of the data *(RATIFIED 2026-12-21)*

**Status:** RATIFIED (owner, answered 2026-12-21 by 00:02Z, first-hand in the LLM Project Orch SA [8a05d3] dialog, "Ratify as written (Recommended)"; repository name "ask-the-pokedex (Recommended)"). Confirmed first-hand in the Pokédex Orch SA dialog, answered by 03:24:28Z, "Confirm + keep traps rule". Drafted by the LLM Project Orch SA, 2026-12-20, from two owner rulings answered 2026-12-20 by
22:41Z (asked ~01:2xZ), first-hand in the LLM Project Orch SA [8a05d3] dialog: repository — "New repo, own data copy
(Recommended)"; visibility — "Private until Stage 6 (Recommended)".

**The problem.** DEC-001 and DEC-004 put the LLM project inside a public GUI repository. That mixes two products in
one history, weakens the project as a standalone piece of work, and makes the LLM lane depend on the Pokédex lane
for every `data/` or `db.py` change (DEC-004 cl.7–8).

**The decision.**
1. Ask the Pokédex lives in a new repository, named `ask-the-pokedex`, **private** until the Stage 6
   write-up; making it public is the owner's act. The owner creates the GitHub repository or tells the LLM lane to.
2. The new repository carries its **own copy** of the Pokémon CSVs and `Type_effectiveness.csv`, its own read-only
   database build, and records the source commit each copy was taken from. Data fixes are not shared
   automatically; a fix is copied across on purpose and noted.
3. DEC-001 (the promise), the ASK stories, `assistant/`, `evals/`, the MCP server and a standalone chat app move to
   the new repository, with their own ledger. Its first entries carry DEC-001 and the LLM-relevant clauses of
   DEC-002 and DEC-003 forward, citing this repository's numbers.
4. In `pokemon-pokedex`: DEC-001 is **SUPERSEDED** by this decision and kept in the ledger. **DEC-004 is superseded
   by DEC-005 except clause 9 (worktrees) and clause 10.** Cross-repository requests between `ask-the-pokedex` and
   `pokemon-pokedex` are peer requests, never approval. The Pokédex lane becomes the only lane writing to
   `pokemon-pokedex`, owns its process documents, and re-cuts its framing page around the GUI.
5. Unchanged: the owner approves stories, ratifies and merges in both repositories; the LLM Project Orch SA may
   read `pokemon-pokedex`.
6. **Data notice, both ways.** The Pokédex lane tells the LLM lane when `data/` or `db.py` changes meaning; the LLM
   lane tells the Pokédex lane when its copy finds an error in the shared CSVs, so the GUI is fixed too.
7. **Clean-up.** Once the new repository holds the LLM documents and the `pokemon-pokedex` docs PR has merged, the
   LLM lane asks the owner to remove the `pokemon-pokedex-llm` worktree and the `docs/process-ledger` branch.
   `LLM_ROADMAP.md` stays excluded through `.git/info/exclude` until it moves, and stays out of git in the new
   repository too, because that repository goes public at Stage 6.

**What this is NOT.** Not other projects, which stay in their own repositories. Not a change
to the Pokédex GUI. Not permission to create, push to or publish any GitHub repository without the owner's ask.

**Effectivity.** Clauses 1–7 on ratification. The supersession in clause 4 lands when the docs PR in
`pokemon-pokedex` merges (`PENDING-DOCS` until then).

**Rules out:** `pages/1_Ask_the_Pokedex.py` in this repository; reading `pokemon-pokedex/pokemon.duckdb` from the new
repository. **Depends on:** DEC-001–004. **Supersedes:** DEC-001 (in this repository); DEC-004 except cl.9–10.

**Drafting history.** Clause 4 (whole-decision wording for DEC-004, framing re-cut by the Pokédex lane), clause 6
(two-way notice) and clause 7 (clean-up owner) fold the Pokédex Orch SA's four amendments, sent 2026-12-20 ~22:4xZ
as a peer request. Pokédex lane: no objection.

> **Annotation — reworded before first publication (2026-12-21, owner ruling "Neutralize before commit", first-hand
> in the Pokédex Orch SA dialog, answered by 03:24:28Z).** Personal references were replaced with neutral words before
> this ledger was first committed to the public repository. Meaning unchanged.

---

## House rules for this file

- **Proposer proposes, the architect numbers, the owner ratifies.** Anyone may draft a candidate; only the owner's
  ratification makes it law.
- **Every ruling is recorded with** what was ruled · who ruled · when (UTC, at the precision actually known) · in
  whose dialog · the owner's own words.
- **A decision is not fully ratified until the document corrections it names have landed**; until then its queue row
  reads `PENDING-DOCS`.
- **Scope changes get their own decision.** Status prose may never narrow product scope.
- **Check a candidate against the framing page before ratifying** — and write the divergence, or "none found".
- **Annotate, don't relitigate.** When a settled decision's evidence drifts, add a dated annotation under it.
