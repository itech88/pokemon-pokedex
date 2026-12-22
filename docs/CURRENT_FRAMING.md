# CURRENT FRAMING — pokemon-pokedex

*The one non-moving page that carries the project's present direction. Read **first** at every boot. It never
carries state — progress lives in `docs/STATE.md`.*

> *Whoever changes the project's direction re-cuts this page in the same change.*

**Last re-cut:** 2026-12-21 · **by:** Pokédex Orch SA (draft, per DEC-005 cl.4) · **ratified by:** owner, 2026-12-21, answered by 03:50:28Z, first-hand in the Pokédex Orch SA [9b56bb] dialog, "Ratify as written (Recommended)"; POKEDEX-2 wording in the release table corrected by the owner, 2026-12-21 07:33Z, in chat with the Pokédex Orch SA [9b56bb], "yes to all three"; known-limits paragraph replaced at the code freeze, approved by the owner 2026-12-22, by 19:20Z, in chat with the Pokédex Orch SA [199449], "Merged #6, yes, approve the wording and the docs PR"

---

## What we are building, in one sentence

**A visual Pokédex for young fans:** browse all 1,025 Pokémon (Generations I–IX) by generation, and see each one's
picture, stats, traits, where to find it and how it evolves — every fact shown comes from this repository's own data,
and the app runs locally on the owner's machine.

## What the current release promises — and does not

| In this release | Explicitly not in this release |
|---|---|
| Game-selection screen, one Pokédex per generation, search and Legendary filter, "Surprise me!" | Public deployment — needs its own decision (DEC-002 cl.3) |
| Detail tabs: Overview, Physical Traits (incl. locations, catch difficulty, type matchups), Evolution | Ask the Pokédex / any LLM feature — moved to `ask-the-pokedex` (DEC-005) |
| A sprite for every Pokémon (POKEDEX-1); jumps are never hidden by an old, submitted search (POKEDEX-2) | Data beyond `data/*.csv` — no live API calls for facts |
| A Playwright UI suite in `test_ui.py`, one test per scenario in `features/*.feature` | Real business or client data, ever |

**Known limits at the freeze** (list in `docs/STATE.md`): some evolution steps and regions are missing, and the app
says so. Evolutions are stored per species, not per form, so Farfetch'd is shown evolving into Sirfetch'd, which only
its Galarian form does. A few region entries may be wrong. Description text and images have not been checked.

## The governing decisions

| Decision | What it settles | State |
|---|---|---|
| `DEC-001` | The Ask the Pokédex promise | ⛔ SUPERSEDED 2026-12-21 by DEC-005 (kept as history) |
| `DEC-002` | Merge and publication policy: the owner merges; merges deploy nothing; public repo, so what may be committed | ✅ RATIFIED 2026-12-18 |
| `DEC-003` | Seed+ process; stories in `product/stories/`, scenarios in `features/`; author ≠ reviewer; model floor | ✅ RATIFIED 2026-12-18 (cl.2 annotated) |
| `DEC-004` | Two SA lanes | ⛔ SUPERSEDED by DEC-005 except cl.9–10 |
| `DEC-005` | Ask the Pokédex leaves for its own private repository; the Pokédex lane owns this one | ✅ RATIFIED 2026-12-21 |

## Data traps — each produces a confident wrong answer on screen

*Measured 2026-12-20 ~00:46Z against `pokemon.duckdb` and a fresh build from `data/` (identical). Re-measure before
quoting in a test.*

- **Alternate forms:** `raw_pokemon` has 1,350 rows for 1,025 Pokémon; `pokedex_full` drops 324 names containing `(`.
- **Farfetch'd appears twice** in `pokedex_full` (`Farfetchd Galar` has no bracket). Names use a curly `’`
  (`Farfetch’d` #83, `Sirfetch’d` #865), so a typed straight `'` does not match.
- **Dual types:** `pokemon_traits` joins matchups on `Type1` only; 526 Pokémon have a `Type2`. Combine both types.
- **Sparse type chart:** `Types_Attributes.csv` stores only the 120 non-neutral pairs, as lists. A pair not listed is
  1.0 damage, not missing data.
- **Gender rate 0 means all-male**, not missing (26 species). `-1` means genderless.
- **Locations incomplete:** 642 of 1,025 Pokémon have any (Bulbasaur has none).
- **Blank evolution conditions:** 28 edges have no condition columns; 6 are bare level-up (e.g. Eevee → Sylveon)
  where the real condition is missing. Say the data is blank; never fill it in.
- **No auto-rebuild:** `get_con()` builds `pokemon.duckdb` only if missing — delete it after changing `db.py`.

## What would prove this direction wrong

If a young user cannot trust what a screen says — **any wrong fact a user can see that is not listed above as a
known wrong fact with a story behind it** — the release is not fit to show, and fixing it outranks new features.

## What is superseded

| Earlier framing | Superseded by | Date |
|---|---|---|
| Roadmap path `docs/stories/ASK.md` for stories | `product/stories/` + `features/` (DEC-003, owner ruling) | 2026-12-17 |
| "Ask the Pokédex" as this repository's direction | The visual Pokédex; Ask the Pokédex moved to `ask-the-pokedex` (DEC-005) | 2026-12-21 |
| "Partial type chart" | "Sparse type chart" — the chart is complete, stored sparsely (measured) | 2026-12-21 |
