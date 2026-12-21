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

---

## POKEDEX-4 — Gender is right for all-male Pokémon

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** a young Pokémon fan,
**I want** the real gender split,
**so that** I'm not told a male Pokémon has no gender.

**Context.** A gender rate of 0 means all male and -1 means genderless. The code turned 0 into -1, so 26 all-male species showed "Genderless".

```gherkin
Scenario: POKEDEX-4a An all-male Pokémon
  When I open Physical Traits for Tauros (#128)
  Then I see "♂ 100%" and not "Genderless"

Scenario: POKEDEX-4b A genderless Pokémon
  When I open Physical Traits for Magnemite (#81)
  Then I see "Genderless"
```

---

## POKEDEX-5 — Matchups use both types

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** a young Pokémon fan,
**I want** matchups that count both types,
**so that** I choose the right Pokémon for a battle.

**Context.** Matchups used the first type only, so all 526 dual-type Pokémon were wrong or incomplete. Abilities that change matchups (such as Levitate) are not counted.

```gherkin
Scenario: POKEDEX-5a A dual-type Pokémon
  When I open Physical Traits for Charizard (#6)
  Then it is weak to Rock (4×), Water (2×) and Electric (2×)
  And it resists Bug and Grass (¼×), and Fighting, Steel, Fire and Fairy (½×)
  And it is immune to Ground
  And its attacks are strong against Bug, Steel, Grass, Ice and Fighting

Scenario: POKEDEX-5b A single-type Pokémon
  When I open Physical Traits for Pikachu (#25)
  Then it is weak to Ground (2×) only
```

---

## POKEDEX-6 — Locations are complete and honest

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** a young Pokémon fan,
**I want** every known region, and to be told when data is missing,
**so that** I'm not misled about where to look.

**Context.** 383 Pokémon have no location rows, including all 216 of Generations VIII and IX, and were described as impossible to find in the wild. Only three regions were shown, so 229 Pokémon lost some.

```gherkin
Scenario: POKEDEX-6a No location data
  When I open Physical Traits for Sprigatito (#906)
  Then I see "We don't have location data for this Pokémon"
  And nothing says it can't be found in the wild

Scenario: POKEDEX-6b More than three regions
  When I open Physical Traits for Caterpie (#10)
  Then I see Alola, Johto, Kalos, Kanto and Sinnoh
```

---

## POKEDEX-7 — Size comparisons are true

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** a young Pokémon fan,
**I want** true comparisons,
**so that** I can picture the real size.

**Context.** 123 Pokémon of 1.8–2.5 m were called "taller than a basketball hoop" (3.05 m), and "panda bear" was used for 15–40 kg. Every label was checked against its whole range.

```gherkin
Scenario: POKEDEX-7a Height
  When I open Physical Traits for Venusaur (#3, 2.0 m)
  Then I see "taller than most grown-ups"

Scenario: POKEDEX-7b Weight
  When I view a Pokémon that weighs 15 to 40 kg
  Then it is not compared to a panda bear
```

---

## POKEDEX-8 — Only this computer can open the app

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** the owner,
**I want** the app closed to other devices on my network,
**so that** it stays private.

**Context.** Without a server address Streamlit listens on every network interface.

```gherkin
Scenario: POKEDEX-8a Local only
  When I start the app with its normal settings
  Then it listens on localhost only
```

---

## POKEDEX-9 — A fresh install can run the tests

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** the owner,
**I want** test packages listed at fixed versions,
**so that** the frozen version can be checked later.

**Context.** pytest and playwright were installed by hand and listed nowhere. Checked by hand in a new environment, not by an automated test.

```gherkin
Scenario: POKEDEX-9a Fresh install
  Given a new environment built from the documented install steps
  Then the full test suite runs
```

---

## POKEDEX-10 — No false catch chance

**Status:** APPROVED (owner, 2026-12-21, by 07:46Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-4 to POKEDEX-10, one branch and PR").

**As** a young Pokémon fan,
**I want** an honest catch rating,
**so that** I know what to expect.

**Context.** The app showed the catch score divided by 255 as "% catch chance". The real chance also depends on health and the ball used.

```gherkin
Scenario: POKEDEX-10a Catch score
  When I open Physical Traits for Rattata (#19)
  Then I see "Very Easy" and "Score: 255 out of 255"
  And I do not see "% catch chance"
```

---

## POKEDEX-11 — Only a Pokémon's own abilities

**Status:** APPROVED (owner, 2026-12-21, by 16:44Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-11 to 15 as the last round").

**As** a young Pokémon fan,
**I want** only the abilities this Pokémon can really have,
**so that** I'm not told about another form's abilities.

**Context.** 126 Pokémon also listed abilities of their other forms (163 rows), such as Mega Charizard's. The rows were removed from `data/Pokemon_Abilities.csv`; every remaining row matches the form shown, checked against PokéAPI 2026-12-21.

```gherkin
Scenario: POKEDEX-11a A Pokémon with other forms
  When I open Physical Traits for Charizard (#6)
  Then I see only Blaze and Solar Power (Hidden)
```

---

## POKEDEX-12 — No false encounter chance

**Status:** APPROVED (owner, 2026-12-21, by 16:44Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-11 to 15 as the last round").

**As** a young Pokémon fan,
**I want** to see where a Pokémon lives without a wrong percentage,
**so that** I know what to expect.

**Context.** "Encounter %" was too high on many rows: Caterpie on Road 31 showed 100, but the real best is 50. The column is no longer shown. `EncounterRate` stays in the data, uncorrected.

```gherkin
Scenario: POKEDEX-12a Areas without a percentage
  When I open a region for Caterpie (#10)
  Then I see its areas and no "Encounter %"
```

---

## POKEDEX-13 — Two wrong records corrected

**Status:** APPROVED (owner, 2026-12-21, by 16:44Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-11 to 15 as the last round").

**As** a young Pokémon fan,
**I want** Meltan's evolution and Dipplin's weight to be right,
**so that** I can trust what the Pokédex says.

**Context.** Meltan's evolution was missing, so the page said it does not evolve. Dipplin's weight was 9.7 kg. Both were corrected in the data from PokéAPI.

```gherkin
Scenario: POKEDEX-13a Meltan evolves
  When I open the Evolution tab for Meltan (#808)
  Then I see that it evolves into Melmetal

Scenario: POKEDEX-13b Dipplin's weight
  When I open Physical Traits for Dipplin (#1011)
  Then its weight is 4.4 kg
```

---

## POKEDEX-14 — The app says when its lists are incomplete

**Status:** APPROVED (owner, 2026-12-21, by 16:44Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-11 to 15 as the last round").

**As** a young Pokémon fan,
**I want** to be told when a list may have gaps,
**so that** I don't take a missing step or place as a fact.

**Context.** Some evolution conditions are missing: Hitmonlee and Hitmonchan both say only "Lv 20". Some regions may be missing too. The notes appear on every evolution family and every region list, because the data does not say which entries have gaps. The gaps themselves stay.

```gherkin
Scenario: POKEDEX-14a Evolution steps
  When I open the Evolution tab for Tyrogue (#236)
  Then I see "Some evolutions need extra steps that aren't shown here"

Scenario: POKEDEX-14b Regions
  When I view the regions for Caterpie (#10)
  Then I see "This list may not be complete"
```

---

## POKEDEX-15 — Egg groups use their game names

**Status:** APPROVED (owner, 2026-12-21, by 16:44Z, in chat with the Pokédex Orch SA [199449], "Yes, approve POKEDEX-11 to 15 as the last round").

**As** a young Pokémon fan,
**I want** the egg group names other fans use,
**so that** I can look them up and talk about them.

**Context.** The app showed internal names such as "Plant" and "Humanshape". The data keeps them; the app translates them on the Overview and Physical Traits tabs.

```gherkin
Scenario: POKEDEX-15a Egg group names
  When I open Physical Traits for Bulbasaur (#1)
  Then its egg groups are "Monster / Grass"
```
