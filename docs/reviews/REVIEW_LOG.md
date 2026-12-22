# Review log

*One row per review (DEC-002 cl.6): a code review and a security review by a session other than the author, tied to
the exact state reviewed and the post-fix commit. Newest first.*

| Date (UTC) | Branch / PR | Author | Reviewer | Scope | Reviewed state | Verdict | Post-fix state | Post-fix suite |
|---|---|---|---|---|---|---|---|---|
| 2026-12-21 16:52–16:55Z | `fix/data-errors` / PR — | Pokédex Orch SA [199449] | separately opened session [37e135] | code + security: POKEDEX-11 to POKEDEX-15, including the data files | commit `d90ded8` | approve; 0 blocker, 0 major, 1 minor, 2 nit (all docs). Code freeze: agreed, once merged and the full suite passes on `main` with a rebuilt database | docs-only follow-up commit, not re-reviewed; app, data and tests unchanged | 42/42 passed in the reviewer's run and in the author's (16:49Z) |
| 2026-12-21 07:55–08:02Z | `fix/true-facts` / PR — | Pokédex Orch SA [199449] | separately opened session [37e135] | code + security: POKEDEX-4 to POKEDEX-10 | commit `916eb93` | approve; 0 blocker, 0 major. Code freeze: not yet, because its audit against PokéAPI found older wrong facts in the data | unchanged, `916eb93` | 35/35 passed in the reviewer's run and in the author's new environment (07:51–07:54Z) |
| 2026-12-21 07:36–07:39Z | `fix/search-plain-text` / PR — | Pokédex Orch SA [199449] | separately opened session [37e135] | code + security: POKEDEX-3 (`app.py`, `test_ui.py`, story, scenarios) | patch on `638c9e8e`, patch sha1 `2f6950e3` | approve; 0 findings | committed unchanged as `9d144c9` | 26/26 passed, 07:33–07:35Z (author) and in the reviewer's own run |
| 2026-12-21 06:51–07:01Z | `fix/sprite-fallback-search-reset` / PR — | Pokédex Orch SA [3e025e], then [9b56bb] | separately opened session [37e135] | code + security: `app.py`, `test_ui.py`, POKEDEX-1/2 stories and scenarios | uncommitted on `e62c161`, `git diff \| shasum` = `ab01ef9d` | approve-with-nits; 0 blocker, 0 major, 2 minor, 3 nit | `git diff \| shasum` = `638c9e8e` (test 2c only; same reviewer approved that change, 07:04–07:06Z); committed as `f3d60f2` | 23/23 passed, 07:02–07:03Z, split over three ports |
| 2026-12-20 22:45–22:50Z | `fix/sprite-fallback-search-reset` / PR — | Pokédex Orch SA | fresh subagent started by the author's session, without the author's conversation; **not** an independently opened session | code + security: `app.py`, `test_ui.py`, POKEDEX-1/2 stories and scenarios | uncommitted on `e62c161`, `git diff \| shasum` = `89abac92` | approve-with-nits; 0 blocker, 0 major | `git diff \| shasum` = `15abc6d1`; committed as `f3d60f2` | 23/23 passed, 22:51–22:56Z |

## 2026-12-21 — `fix/data-errors` findings and disposition

| Finding | Severity | Disposition |
|---|---|---|
| `docs/CURRENT_FRAMING.md` still lists three fixed facts as "known wrong facts on screen" | minor | **Open**: framing text, so the owner approves the wording; to land with the freeze record |
| `docs/STATE.md` still has rows for merged work | nit | **Fixed** |
| CSV row counts mix two conventions | nit | **Fixed**: 2,412, counting the header like its neighbours |
| New, not a crash: evolution is stored per species, not per form (Farfetch’d to Sirfetch’d) | — | **Deferred**: post-freeze list in `docs/STATE.md` |

## 2026-12-21 — `fix/sprite-fallback-search-reset`, separate-session review: findings and disposition

| Finding | Severity | Disposition |
|---|---|---|
| Test 2c passes even if "Surprise me!" chooses nothing | minor | **Fixed**: the selection must leave the searched #25; checked to fail when the button's selection line is removed |
| Search text typed but not submitted loses an evolution click (old and new code) | minor | **Deferred**: known limit added to POKEDEX-2 and backlog item, by owner ruling 2026-12-21 |
| Test 2c docstring described an interim version as "before the fix" | nit | **Fixed** |
| `app.py` no longer reads the `AnimatedGifURL` column; the URL rule lives in two places | nit | **Deferred**: no wrong output today |
| `docs/CURRENT_FRAMING.md` says "jumps always land on their target" | nit | **Fixed**: owner approved the corrected wording 2026-12-21 |
| Follow-up: 2c would still pass if the button fell back to the first Pokémon (#1) | nit | **Accepted as is**, on the reviewer's advice |

Reviewer's note: tests 1b, 1c and 2d also pass on the old code; they guard behaviour that already worked.

## 2026-12-20 — `fix/sprite-fallback-search-reset` findings and disposition

| Finding | Severity | Disposition |
|---|---|---|
| "Surprise me!" samples the whole generation and ignores the Legendary radio; cross-gen jumps keep the radio | minor | **Deferred**: on the POKEDEX-3+ backlog (owner ruling "Stories by severity"); a behaviour change needs a story first |
| `test_ui.py` 2c did not assert "the selected Pokémon is the one Surprise me! chose" | minor | **Fixed**: records the choice, then asserts it survives a neutral rerun (re-clicking "✓ Selected"); mutation-checked to fail on the old code |
| Fixed `time.sleep` waits can flake on a loaded machine | minor | **Deferred**: matches the suite's existing pattern; convert suite-wide in its own change |
| Flag assignments and `gif_url` swaps lack scenario citations; 2d comment uncited | nit | **Fixed** |
| `app.py` comment line over 120 characters | nit | **Fixed** |
| `import re` inside `shown_count` | nit | **Fixed** |
| Search input goes into `str.contains` as a regex; "(" crashes (pre-existing, outside the diff) | minor | **Deferred**: first item on the POKEDEX-3+ backlog |
| Security: no injection path in the changed lines (`gif_url` takes `int` only); no secrets or personal data in the diff or the story files | — | none |

Post-fix changes were comments, one import, and a rewritten end of test 2c; the reviewer did not re-review them.
Ruled: a separately opened session must review the final state before the push (owner, 2026-12-21, answered by 03:50:28Z, first-hand in the Pokédex Orch SA [9b56bb] dialog, "Require a separate session
(Recommended)"). That review ran 2026-12-21 06:51–07:01Z (top row).
