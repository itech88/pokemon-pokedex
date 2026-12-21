# pokemon-pokedex — State

*Current state only; history lives in git. Every claim carries its evidence and when it was measured. Rows marked
"relayed" came from the other lane and were not re-measured by the lane that wrote them here.*

## Owner-held items

| Item | Lane | Why it is the owner's | Status | Measured |
|---|---|---|---|---|
| Code freeze | Pokédex | owner asked 2026-12-21 07:33Z: freeze as soon as possible if the SA and the reviewer agree it is stable enough | ⏳ reviewer [37e135] says not yet: no crash found, but unlisted wrong facts are on screen (rows below); owner to rule | 2026-12-21 07:39Z |
| Stage-end explanation of the POKEDEX-2 fix in own words | Pokédex | CLAUDE.md stage-end rule | ⏳ asked | 2026-12-20 ~22:5xZ |
| Merge each PR | Pokédex | DEC-002 | ⏳ three PRs, opened on the owner's word ("Yes, open the 3 PRs in GH"): POKEDEX-1/2 fix, process docs, then POKEDEX-3 | derive with `gh pr list --state open` |

## Lanes (last-known-good refs, 2026-12-21 03:43Z; LLM lane left this repository 2026-12-21, DEC-005)

| Lane | Ref | Folder |
|---|---|---|
| Pokédex Orch SA | `199449` (earlier `9b56bb`; succeeded `3e025e`; knowledge transfer answered 2026-12-21 ~03:42Z) | `pokemon-pokedex/` |
| LLM Project Orch SA | `5c486c` (earlier `1cf4ed`), retiring; successor will announce its ref | `ask-the-pokedex/`, its own repository |

## LLM project

Moved to the private repository `ask-the-pokedex` (DEC-005, 2026-12-21); its state lives there. Pending here: the owner
removes the `pokemon-pokedex-llm` worktree and `docs/process-ledger` branch after this docs PR merges (DEC-005 cl.7).
The owner's folder move on 2026-12-21 broke that worktree's git link; its files are intact and nobody has repaired it.

## Pokédex lane (measured by the Pokédex Orch SA)

| Item | Status | Evidence |
|---|---|---|
| Rung 2 — `fix/sprite-fallback-search-reset` (POKEDEX-1/2) | separate-session review [37e135]: approve-with-nits; test 2c tightened afterwards and approved by the same reviewer, 07:04–07:06Z; committed on its branch | UI suite 23/23 on code diff `638c9e8e`, 2026-12-21 07:02–07:03Z; `docs/reviews/REVIEW_LOG.md` |
| Docs PR (this file and the other process docs; DEC-005 PENDING-DOCS) | on branch `docs/pokedex-process`; framing re-cut ratified 2026-12-21 | `gh pr list` |
| Backlog — owner ruling "Stories by severity (Rec)" | POKEDEX-3+, one branch each, in order: search regex crash; wrong gender for 26 all-male species; dual-type matchups computed in `app.py`; minor defects (straight apostrophe, Surprise me! ignores the Legendary filter, Eevee row alignment); `use_container_width` deprecation; unsubmitted search text beats an evolution click. POKEDEX-3 (search crash) story approved 2026-12-21 07:33Z, "approve POKEDEX-3" | defects measured 2026-12-20 00:46–01:10Z |
| Backlog — owner ruling "Story + bind localhost" | technical story, then add `[server] address = "localhost"` to the existing, tracked `.streamlit/config.toml` on its own branch | — |
| "Surprise me!" with the Legendary filter — reproduced | with "Legendary only" on in Generation I, 4 of 4 clicks stayed on #144. Owner ruled "Narrow story, fix later (Recommended)" 2026-12-21: known limit added to POKEDEX-2, `app.py` comment corrected, fix keeps its backlog place. Evolution links cannot miss this way: no evolution edge joins a legendary to a non-legendary | headless browser run and query on `raw_evolution` × `pokedex_full`, 2026-12-21 03:43Z |
| POKEDEX-3 (search crash) | on branch `fix/search-plain-text`, on top of the POKEDEX-1/2 fix; reviewed by [37e135]: approve, 0 findings | 26/26 passed; 3a and 3b fail on the earlier code, 2026-12-21 07:33–07:35Z |
| Wrong facts found by the freeze review, no story yet | (A) 383 Pokémon with no location data, including all 216 of Generations VIII–IX, are shown as "can't be found in the wild" (`app.py` traits tab, twice); (B) only the first 3 regions are shown, so 229 Pokémon lose some (e.g. Caterpie: Kanto, Sinnoh); (C) 123 Pokémon of 1.7–2.5 m are called "taller than a basketball hoop" (a hoop is 3.05 m) | code read and counts queried by the Pokédex Orch SA, 2026-12-21 07:4xZ |
| Test dependencies unpinned | `requirements.txt` has streamlit, duckdb and pandas only; pytest and playwright are missing, so a rebuilt `.venv` cannot run the suite | read 2026-12-21 03:42Z |
| Test debt | fixed `time.sleep` waits suite-wide (review finding, deferred); a likely instance: `test_game_selection_shows_9_cards` failed once as the first test of a full run (22/23, run 03:41–03:46Z), then passed 3/3 alone and in a full 23/23 run split over three ports (03:47–03:48Z, code diff `15abc6d1`), cause not proven; `test_evolution_tab_click_navigates_to_family_member` is vacuous (grid always prints `#0006`) — POKEDEX-2b covers the behaviour | review 2026-12-20 22:50Z |
