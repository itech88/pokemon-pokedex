# pokemon-pokedex — State

*Current state only; history lives in git. Every claim carries its evidence and when it was measured. Rows marked
"relayed" came from the other lane and were not re-measured by the lane that wrote them here.*

## Owner-held items

| Item | Lane | Why it is the owner's | Status | Measured |
|---|---|---|---|---|
| Code freeze | Pokédex | owner ruled "Fix all wrong facts, then freeze (Recommended)", 2026-12-21, and approved POKEDEX-11 to 15 "as the last round" | ⏳ reviewer [37e135] and the Pokédex Orch SA both agree to freeze once this holds: after the `fix/data-errors` PR merges: rebuild `pokemon.duckdb`, run the full suite on `main` and record that commit here as the freeze point. Later finds go on a post-freeze list unless they crash the app | 2026-12-21 16:44Z |
| Stage-end explanation of the POKEDEX-2 fix in own words | Pokédex | CLAUDE.md stage-end rule | ⏳ asked | 2026-12-20 ~22:5xZ |
| Merge each PR | Pokédex | DEC-002 | #2 to #5 merged by the owner, 2026-12-21 16:37–16:41Z (`main` at `00cd88b`); ⏳ `fix/data-errors` next | derive with `gh pr list --state open` |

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
| POKEDEX-1 to POKEDEX-10 and the process docs | merged by the owner in PRs #2 to #5, 2026-12-21 16:37–16:41Z | `docs/reviews/REVIEW_LOG.md` |
| "Surprise me!" with the Legendary filter — reproduced | with "Legendary only" on in Generation I, 4 of 4 clicks stayed on #144. Owner ruled "Narrow story, fix later (Recommended)" 2026-12-21: known limit added to POKEDEX-2, `app.py` comment corrected, fix keeps its backlog place. Evolution links cannot miss this way: no evolution edge joins a legendary to a non-legendary | headless browser run and query on `raw_evolution` × `pokedex_full`, 2026-12-21 03:43Z |
| POKEDEX-11 to POKEDEX-15 (data errors, last round before the freeze) | on branch `fix/data-errors`, reviewed: approve: 163 ability rows of other forms removed; "Encounter %" no longer shown; Meltan to Melmetal added; Dipplin 4.4 kg; notes for incomplete evolution steps and regions; egg groups by game names | 42/42 passed in three parts, 2026-12-21 16:49Z; the 7 new tests fail on the earlier code; abilities, egg groups, areas, evolution membership and weight checked on all 1,025 pages against PokéAPI and the data, 0 mismatches |
| Post-freeze list: minor defects (each needs a story) | straight apostrophe in Farfetch’d and Sirfetch’d; "Surprise me!" ignores the Legendary filter; unsubmitted search text beats an evolution click; Eevee row alignment; `use_container_width` deprecation | measured 2026-12-20 and 2026-12-21; POKEDEX-2 known limits |
| Post-freeze list: data gaps | evolution is stored per species, not per form, so Farfetch’d (#83) is shown evolving into Sirfetch’d, which only the Galarian form does (others not counted); at least 26 evolution labels lack a condition and region lists are incomplete (the app says so for both); 8 region entries come from Alolan forms only, and Azelf is listed in Johto; `EncounterRate` in the data is too high on many rows (not shown) | reviewer [37e135], 2026-12-21; not all re-checked by the Pokédex Orch SA |
| Not audited | description text, images, individual locations beyond their region | — |
| Test debt | fixed `time.sleep` waits suite-wide (review finding, deferred); a likely instance: `test_game_selection_shows_9_cards` failed once as the first test of a full run (22/23, run 03:41–03:46Z), then passed 3/3 alone and in a full 23/23 run split over three ports (03:47–03:48Z, code diff `15abc6d1`), cause not proven; `test_evolution_tab_click_navigates_to_family_member` is vacuous (grid always prints `#0006`) — POKEDEX-2b covers the behaviour | review 2026-12-20 22:50Z |
