# POKEDEX — stories for the visual Pokédex

*Area `POKEDEX`: the existing browse-and-detail screens. Stories here were written **after** the code they describe
(back-filled, DEC-003), so they state the behaviour **as built**; known limits are flagged as limits, not specified
as intent. Scenarios: `features/pokedex.feature`.*

---

## POKEDEX-1 — Every Pokémon shows a sprite, even without an animated one

**Status:** APPROVED as amended (owner, 2026-12-20, answered after 01:17Z and by 22:40:30Z, first-hand in the Pokédex Orch SA dialog, "Approve amended story"). First approved by the owner 2026-12-20 ~00:3x–00:53Z, first-hand in the LLM Project Orch SA [8a05d3] dialog, "I approve"; approval confirmed first-hand in the Pokédex Orch SA dialog ~01:0xZ, "Fix both, amend story 1", which also ordered this amendment. Amended 2026-12-20 by the Pokédex Orch SA: the list shrinks from 21 to the 14 numbers measured missing upstream; scenario 1c added. Back-filled for the uncommitted `app.py` change.

**As** a young Pokémon fan browsing the Pokédex,
**I want** every Pokémon to show a picture in its sprite slots,
**so that** no Pokémon looks broken or missing.

**Context.** Animated sprites come from the upstream `showdown/` GIF set, which has no file for 14 late Generation IX
Pokémon (dex numbers 990–995, 1006, 1008, 1010, 1017, 1022–1025; measured by HEAD request 2026-12-20 ~01:05Z,
all 404). Their still sprite exists. Numbers 1001–1004 and 1014–1016 do have an animated file (200) and keep it.
A browser-side fallback is not possible because Streamlit strips `onerror` handlers from HTML.

```gherkin
Scenario: POKEDEX-1a A Pokémon with no animated sprite shows its still sprite
  Given I am viewing Generation IX
  When I select Pecharunt (#1025)
  Then its sprite is the still image for #1025
  And no image request goes to the animated set for #1025

Scenario: POKEDEX-1b A Pokémon with an animated sprite still animates
  Given I am viewing Generation I
  When I select Charizard (#6)
  Then its sprite is the animated image for #6

Scenario: POKEDEX-1c A late Generation IX Pokémon that has an animated sprite keeps it
  Given I am viewing Generation IX
  When I select Wo-Chien (#1001)
  Then its sprite is the animated image for #1001
```

**Known limit (flagged, not intended).** The 14 numbers are a fixed list in `app.py`. If the upstream set is missing
any other Pokémon, or later adds these, the list does not notice — that Pokémon shows a broken image, or keeps the
still one.

---

## POKEDEX-2 — Jumping to a Pokémon always lands on that Pokémon

**Status:** APPROVED (owner, 2026-12-20 ~00:3x–00:53Z, first-hand in the LLM Project Orch SA [8a05d3] dialog, "I approve"). Back-filled 2026-12-20 for the uncommitted `app.py` change.

**As** a Pokédex user who has typed a search,
**I want** an evolution link or "Surprise me!" to take me to the Pokémon I chose,
**so that** I never land on an empty page or snap back to my old search result.

**Context.** Before the change, the search box kept its text across a jump. A cross-generation evolution link
carried the old generation's search into the new one ("No Pokémon match that search"), and a jump to a Pokémon the
search hid snapped back to the first search result.

```gherkin
Scenario: POKEDEX-2a A cross-generation evolution link clears the search
  Given I am viewing Generation II
  And I have searched for "Togepi"
  When I open the Evolution tab and click Togekiss
  Then I am viewing Generation IV with Togekiss (#468) selected
  And the search box is empty
  And I do not see "No Pokémon match that search"

Scenario: POKEDEX-2b An evolution link within a generation lands on the target
  Given I am viewing Generation I
  And I have searched for "Charmander"
  When I open the Evolution tab and click Charizard
  Then Charizard (#6) is selected
  And the search box is empty

Scenario: POKEDEX-2c "Surprise me!" clears the search
  Given I am viewing Generation I
  And I have searched for "Pikachu"
  When I click "Surprise me!"
  Then the search box is empty
  And the selected Pokémon is the one "Surprise me!" chose

Scenario: POKEDEX-2d Typing a search still moves the selection to the first match
  Given I am viewing Generation I with Bulbasaur (#1) selected
  When I search for "Charm"
  Then Charmander (#4) is selected
```

*2d is behaviour that existed before this change and must not regress.*

**Known limit (flagged, not intended).** This story covers jumps hidden by the *search*. "Surprise me!" still ignores
the Legendary filter: with "Legendary only" on in Generation I, 4 of 4 clicks stayed on Articuno (#144) (measured
2026-12-21 03:43Z). The defect predates this change and gets its own story from the backlog. Evolution links are not
affected: no evolution in the data joins a legendary to a non-legendary. Narrowed by owner, 2026-12-21, answered by 03:50:28Z, first-hand in the Pokédex Orch SA [9b56bb] dialog, "Narrow story, fix later
(Recommended)".

**Known limit (flagged, not intended).** Search text typed but not submitted (no Enter) still wins over an evolution
click: search Charmander, open Evolution, type "Pikachu" without Enter, click Charizard, and the page shows Pikachu
(#25). Found in review 2026-12-21; the same on the code before this change. On the backlog. Added by the owner, 2026-12-21 07:33Z, in chat with the Pokédex Orch SA [9b56bb], "yes to all three".

---

## POKEDEX-3 — Any text in the search box is safe

**Status:** APPROVED (owner, 2026-12-21 07:33Z, in chat with the Pokédex Orch SA [9b56bb], "yes to all three, approve POKEDEX-3").

**As** a young Pokémon fan,
**I want** to type anything in the search box,
**so that** a stray symbol never breaks the page.

**Context.** The search text was treated as a regular expression: `(`, `[`, `+`, `*`, `?` and `\` showed an error page,
and `.` matched all 151 Generation I Pokémon (reproduced in a browser, 2026-12-21 07:02Z). In the table below, `\\` is
one backslash, escaped for Gherkin.

```gherkin
Scenario Outline: POKEDEX-3a A symbol in the search never breaks the page
  Given I am viewing Generation I
  When I search for "<text>"
  Then I see "No Pokémon match that search"
  And I do not see an error
  Examples:
    | text |
    | (    |
    | [    |
    | +    |
    | *    |
    | ?    |
    | \\   |

Scenario: POKEDEX-3b A full stop matches only names that contain one
  Given I am viewing Generation I
  When I search for "."
  Then only Mr. Mime (#122) is shown

Scenario: POKEDEX-3c Ordinary searches still ignore capital letters
  Given I am viewing Generation I
  When I search for "CHARM"
  Then Charmander (#4) is selected
```
