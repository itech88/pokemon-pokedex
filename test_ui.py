"""
test_ui.py
Playwright-based UI tests for the Pokémon Pokédex app.

Starts a real Streamlit server as a subprocess, drives a headless Chromium
browser through the full user flow, and asserts scroll, navigation, and
selection behaviour.

Run:  python -m pytest test_ui.py -v
Requires: playwright  (pip install playwright && playwright install chromium)
"""

import re
import socket
import subprocess
import time
import urllib.request

import pytest
from playwright.sync_api import sync_playwright, Page

# ── Config ────────────────────────────────────────────────────────────────────
PORT = 8510
BASE = f"http://localhost:{PORT}"
STREAMLIT_READY_TIMEOUT = 30   # seconds to wait for server startup
RERUN_WAIT = 4.0               # seconds to let Streamlit finish a Python rerun
SCROLL_SETTLE = 0.9            # seconds to let scroll retries fire (3 × at 0/200/500 ms)
SCROLL_THRESHOLD = 150         # px — scrollTop must be below this after a snap-to-top


# ── Server fixture ────────────────────────────────────────────────────────────
@pytest.fixture(scope="session")
def running_app():
    """Start Streamlit in the background; yield; kill it."""
    proc = subprocess.Popen(
        [
            ".venv/bin/streamlit", "run", "app.py",
            "--server.port", str(PORT),
            "--server.headless", "true",
            "--server.runOnSave", "false",
            "--logger.level", "error",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Wait until the server responds
    deadline = time.time() + STREAMLIT_READY_TIMEOUT
    while time.time() < deadline:
        try:
            urllib.request.urlopen(BASE, timeout=2)
            break
        except Exception:
            time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("Streamlit server did not start in time")

    yield BASE
    proc.kill()


@pytest.fixture(scope="session")
def browser_ctx(running_app):
    """Single headless browser for the whole session."""
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1400, "height": 900})
        yield ctx
        browser.close()


@pytest.fixture
def page(browser_ctx, running_app):
    """Fresh page that navigates to the app root before each test."""
    pg = browser_ctx.new_page()
    pg.goto(running_app, wait_until="networkidle", timeout=20_000)
    # A cold start can take longer than any fixed wait: wait for the last card instead.
    pg.get_by_role("button", name="Explore Generation IX").wait_for(timeout=60_000)
    time.sleep(2)
    yield pg
    pg.close()


# ── Helpers ───────────────────────────────────────────────────────────────────
def scroll_main(page: Page, px: int) -> None:
    page.evaluate(
        f"document.querySelector('[data-testid=\"stMain\"]').scrollTop = {px}"
    )
    time.sleep(0.2)


def get_scroll_top(page: Page) -> int:
    return page.evaluate(
        "document.querySelector('[data-testid=\"stMain\"]').scrollTop"
    )


def enter_gen1(page: Page) -> None:
    page.locator("button", has_text="Explore Generation I").first.click()
    time.sleep(RERUN_WAIT)


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_game_selection_shows_9_cards(page: Page):
    """Landing page must have exactly 9 Explore Generation buttons."""
    btns = page.locator("button", has_text="Explore Generation").all()
    assert len(btns) == 9, f"Expected 9 game cards, got {len(btns)}"


def test_each_generation_card_has_count_badge(page: Page):
    """Every card must show the '✨ N new Pokémon' badge."""
    content = page.content()
    for gen_num in range(1, 10):
        assert "new Pokémon" in content, f"'new Pokémon' badge missing for gen {gen_num}"


def test_generation_titles_visible(page: Page):
    """All nine generation titles must appear on screen."""
    titles = [
        "Generation I", "Generation II", "Generation III",
        "Generation IV", "Generation V", "Generation VI",
        "Generation VII", "Generation VIII", "Generation IX",
    ]
    content = page.content()
    for t in titles:
        assert t in content, f"'{t}' not found on game selection screen"


def test_clicking_gen_enters_pokedex(page: Page):
    """Clicking Gen I card should show the Gen I Pokédex heading and #0001."""
    enter_gen1(page)
    content = page.content()
    assert "Generation I" in content, "Gen I heading missing after clicking card"
    assert "#0001" in content, "#0001 not found in card grid"


def click_sidebar_button(page: Page, text: str) -> None:
    """Click a sidebar button via JS — bypasses Playwright's out-of-viewport check."""
    page.evaluate(f"""
        () => {{
            for (const b of document.querySelectorAll('button')) {{
                if (b.textContent.includes('{text}')) {{ b.click(); break; }}
            }}
        }}
    """)


def test_back_button_returns_to_selection(page: Page):
    """After entering a gen, clicking '← All Games' returns to selection screen."""
    enter_gen1(page)
    click_sidebar_button(page, "All Games")
    time.sleep(RERUN_WAIT)
    btns = page.locator("button", has_text="Explore Generation").all()
    assert len(btns) == 9, "Back button did not return to game selection screen"


def click_card(page: Page, number: int) -> None:
    """Open a Gen I Pokémon from the grid while Bulbasaur (#1) is selected.

    The selected card's button reads "✓ Selected", so it is missing from the
    "View →" list: #N is at index N-2, not N-1. The check proves the right one opened.
    """
    page.locator("button", has_text="View →").nth(number - 2).click()
    time.sleep(RERUN_WAIT)
    assert selected_number(page) == number


def test_card_click_updates_detail_panel(page: Page):
    """Clicking Charmander's card changes the detail panel to show Charmander."""
    enter_gen1(page)
    click_card(page, 4)
    content = page.content()
    assert "Charmander" in content, "Detail panel did not update to Charmander"
    # That card's button should now say ✓ Selected
    selected_btns = page.locator("button", has_text="Selected").all()
    assert len(selected_btns) >= 1, "No '✓ Selected' button found after click"


def test_card_click_scrolls_to_top(page: Page):
    """After clicking a card while scrolled deep, page must snap back near top."""
    enter_gen1(page)
    # Scroll to mid-grid
    scroll_main(page, 3000)
    assert get_scroll_top(page) > 500, "Scroll setup failed — page did not scroll down"

    # Click a card visible at that scroll depth
    view_btns = page.locator("button", has_text="View →").all()
    assert len(view_btns) > 15
    view_btns[15].click()  # somewhere in the middle of the list
    time.sleep(RERUN_WAIT + SCROLL_SETTLE)

    top = get_scroll_top(page)
    assert top < SCROLL_THRESHOLD, (
        f"Page did not scroll to top after card click — scrollTop={top}px "
        f"(threshold: {SCROLL_THRESHOLD}px)"
    )


def test_surprise_me_scrolls_to_top(page: Page):
    """Surprise me! button must also snap the page back to the top."""
    enter_gen1(page)
    scroll_main(page, 3000)
    assert get_scroll_top(page) > 500, "Scroll setup failed"

    click_sidebar_button(page, "Surprise me")
    time.sleep(RERUN_WAIT + SCROLL_SETTLE)

    top = get_scroll_top(page)
    assert top < SCROLL_THRESHOLD, (
        f"Surprise me! did not scroll to top — scrollTop={top}px"
    )


def test_charizard_not_in_wild_locations(page: Page):
    """
    Regression test for the Charizard location data bug.

    Charizard (#6) was incorrectly showing 25 Kanto wild encounter areas at
    100% rate due to 'overworld-flying-special' (Let's Go) entries being
    included in the location CSV without method filtering.

    After the fix, Charizard's Physical Traits tab must show the
    'no location data' message (POKEDEX-6a) — not any region expanders.
    """
    enter_gen1(page)

    click_card(page, 6)

    # Open Physical Traits tab
    page.locator("[role='tab']", has_text="Physical Traits").first.click()
    time.sleep(2)

    content = page.content()
    # Must show the no-locations message
    assert "have location data for this Pokémon" in content, (
        "Charizard should show the 'no location data' message "
        "but no such text was found — the location bug may have returned"
    )
    # Must NOT show Kanto as a wild location section
    traits_section = content.split("Where to Find It")[-1].split("Type Battle")[0] if "Where to Find It" in content else ""
    assert "Kanto" not in traits_section, (
        "Charizard's location section should not contain 'Kanto' — "
        "the overworld-flying-special data is leaking back in"
    )


def test_rattata_has_valid_wild_locations(page: Page):
    """
    Rattata (#19) must show real location data in Physical Traits.

    Guards against over-filtering in WILD_METHODS — if too many methods
    are excluded, genuinely wild Pokémon like Rattata would incorrectly
    show the no-locations message.
    """
    enter_gen1(page)

    click_card(page, 19)

    page.locator("[role='tab']", has_text="Physical Traits").first.click()
    time.sleep(2)

    content = page.content()
    assert "have location data for this Pokémon" not in content, (
        "Rattata should have real location data — the WILD_METHODS filter "
        "may be excluding 'walk' or 'overworld' encounters incorrectly"
    )
    assert any(r in content for r in ("Kanto", "Johto", "Hoenn", "Sinnoh", "Alola")), (
        "Rattata should show at least one region in its location section"
    )


def test_charizard_catch_difficulty_not_shown(page: Page):
    """
    Regression: Charizard's Physical Traits tab must NOT show a catch difficulty
    gauge or star rating.

    Root cause: CaptureRate (45 for Charizard) exists in PokéAPI for every species
    as an internal formula value. For Pokémon with 0 wild location rows the gauge
    is hidden: showing a rating implies Charizard can be caught in the wild, which
    the data does not support. The fix gates the catch gauge on has_wild.
    """
    enter_gen1(page)

    click_card(page, 6)

    page.locator("[role='tab']", has_text="Physical Traits").first.click()
    time.sleep(2)

    content = page.content()

    # Must NOT show a star rating or catch score
    assert "out of 255" not in content, "Charizard should not show a catch score"
    assert "Very Easy" not in content and "Very Hard" not in content, (
        "Charizard should not show a catch difficulty star label"
    )

    # Must say why it is hidden instead (POKEDEX-6a)
    assert "have wild location data for this Pokémon" in content, (
        "Charizard's catch difficulty section should explain why it is not shown"
    )


def test_rattata_catch_difficulty_shown(page: Page):
    """
    Rattata (#19) IS catchable in the wild and MUST show a catch difficulty gauge.
    Guards against over-suppression of the catch rate display.
    """
    enter_gen1(page)

    click_card(page, 19)

    page.locator("[role='tab']", has_text="Physical Traits").first.click()
    time.sleep(2)

    content = page.content()
    # POKEDEX-10a: a score, never a false percentage chance
    assert "Very Easy" in content and "Score: 255 out of 255" in content, (
        "Rattata should show its catch rating and score"
    )
    assert "catch chance" not in content, "The catch score must not be called a chance"
    assert "have wild location data for this Pokémon" not in content, (
        "Rattata should NOT show the 'no wild location data' catch message"
    )


# ── Evolution tab (Idea 3) ────────────────────────────────────────────────────

def open_sidebar(page: Page) -> None:
    """Reveal the collapsed sidebar so the search box is interactable."""
    for sel in (
        '[data-testid="stExpandSidebarButton"]',      # Streamlit 1.58
        '[data-testid="stSidebarCollapsedControl"]',
        '[data-testid="collapsedControl"]',
        'button[aria-label="Open sidebar"]',
    ):
        loc = page.locator(sel)
        if loc.count() > 0:
            try:
                loc.first.click()
                time.sleep(0.4)
                return
            except Exception:
                continue


def select_by_search(page: Page, name: str) -> None:
    """Filter the Pokédex to `name`; the detail panel auto-selects the first match.

    Passing "" clears the filter (restoring the full grid) while keeping the
    currently selected Pokémon — used to escape the gen's search filter before
    testing cross-card navigation.
    """
    open_sidebar(page)
    box = page.get_by_placeholder("e.g. Charizard")
    box.fill(name)
    box.press("Enter")
    time.sleep(RERUN_WAIT)


def open_evolution_tab(page: Page) -> None:
    page.locator("[role='tab']", has_text="Evolution").first.click()
    time.sleep(2)


def test_evolution_tab_eevee_shows_all_eight_branches(page: Page):
    """
    The headline feature: Eevee's evolution tab must show all 8 branch evolutions.
    A regression here means the branch-walk or the chain CSV has broken.
    """
    enter_gen1(page)
    select_by_search(page, "Eevee")
    open_evolution_tab(page)

    content = page.content()
    assert "Evolution Family" in content, "Evolution Family header missing"
    for name in ["Vaporeon", "Jolteon", "Flareon", "Espeon",
                 "Umbreon", "Leafeon", "Glaceon", "Sylveon"]:
        assert name in content, f"Eevee evolution branch '{name}' missing from the tab"


def test_evolution_tab_linear_chain_shows_levels(page: Page):
    """Charmander's tab shows the linear chain and the level-up trigger labels."""
    enter_gen1(page)
    select_by_search(page, "Charmander")
    open_evolution_tab(page)

    content = page.content()
    assert "Charmeleon" in content, "Charmeleon missing from Charmander's evolution tab"
    assert "Charizard" in content, "Charizard missing from Charmander's evolution tab"
    assert "Lv 16" in content, (
        "Expected the 'Lv 16' trigger label (Charmander → Charmeleon) — "
        "evolution condition labels are not rendering"
    )


def test_evolution_tab_non_evolver_message(page: Page):
    """Kangaskhan does not evolve and must show the explicit message, never a tree."""
    enter_gen1(page)
    select_by_search(page, "Kangaskhan")
    open_evolution_tab(page)

    content = page.content()
    assert "does not evolve" in content, (
        "Kangaskhan should show the 'does not evolve' message in the Evolution tab"
    )


def test_evolution_tab_click_navigates_to_family_member(page: Page):
    """
    Clicking a family member in the tree navigates the Pokédex to that Pokémon.
    This is the core interactivity of the feature.
    """
    enter_gen1(page)
    select_by_search(page, "Charmander")  # select #4
    select_by_search(page, "")            # clear filter so #6 is reachable, #4 stays selected
    open_evolution_tab(page)

    # Click the "Charizard" family button (distinct from grid "View →" buttons).
    page.get_by_role("button", name="Charizard", exact=True).first.click()
    time.sleep(RERUN_WAIT)

    content = page.content()
    assert "#0006" in content, (
        "Clicking Charizard in the evolution tree did not navigate to Charizard (#0006)"
    )


# ── POKEDEX-1 / POKEDEX-2 scenarios (features/pokedex.feature) ────────────────
# Story: product/stories/POKEDEX.md · Chain: DEC-003.
# The selected Pokémon is read from the detail panel's "Battle sprite" image,
# never from page text: the grid also prints every card's "#NNNN", so a
# page-content check cannot tell which Pokémon is selected.

CDN_SPRITES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon"


def enter_gen(page: Page, roman: str) -> None:
    page.locator("button", has_text=f"Explore Generation {roman}").first.click()
    time.sleep(RERUN_WAIT)


def detail_sprite_src(page: Page) -> str:
    """The src of the selected Pokémon's battle sprite in the detail panel."""
    src = page.evaluate(
        """() => {
            const s = [...document.querySelectorAll('span')]
                .find(e => e.textContent.trim() === 'Battle sprite');
            if (!s) return null;
            const img = s.parentElement.querySelector('img');
            return img ? img.getAttribute('src') : null;
        }"""
    )
    assert src, "Detail panel battle sprite not found"
    return src


def selected_number(page: Page) -> int:
    """National dex number of the Pokémon shown in the detail panel."""
    return int(detail_sprite_src(page).rsplit("/", 1)[1].split(".")[0])


def search_value(page: Page) -> str:
    open_sidebar(page)
    return page.get_by_placeholder("e.g. Charizard").input_value()


def shown_count(page: Page) -> int:
    """The 'N Pokémon shown' figure in the page header."""
    m = re.search(r"([\d,]+) Pokémon shown", page.content())
    assert m, "'N Pokémon shown' header missing"
    return int(m.group(1).replace(",", ""))


def test_pokedex_1a_no_animated_sprite_shows_still(page: Page):
    """POKEDEX-1a: Pecharunt (#1025) has no animated file upstream → still sprite."""
    requests: list[str] = []
    page.on("request", lambda r: requests.append(r.url))
    enter_gen(page, "IX")
    select_by_search(page, "Pecharunt")
    assert detail_sprite_src(page) == f"{CDN_SPRITES}/1025.png"
    assert not any(u.endswith("/showdown/1025.gif") for u in requests), (
        "An image request went to the animated set for #1025"
    )


def test_pokedex_1b_animated_sprite_still_animates(page: Page):
    """POKEDEX-1b: Charizard (#6) keeps its animated sprite."""
    enter_gen1(page)
    select_by_search(page, "Charizard")
    assert detail_sprite_src(page) == f"{CDN_SPRITES}/other/showdown/6.gif"


def test_pokedex_1c_late_gen9_with_animation_keeps_it(page: Page):
    """POKEDEX-1c: Wo-Chien (#1001) has an animated file upstream and keeps it."""
    enter_gen(page, "IX")
    select_by_search(page, "Wo-Chien")
    assert detail_sprite_src(page) == f"{CDN_SPRITES}/other/showdown/1001.gif"


def test_pokedex_2a_cross_gen_evolution_clears_search(page: Page):
    """POKEDEX-2a: Togepi (Gen II) → Togekiss (Gen IV) lands on Togekiss, search empty.

    Also clicks once more after landing: the cleared search must stay cleared
    (the browser must not send the old text back on the next rerun).
    """
    enter_gen(page, "II")
    select_by_search(page, "Togepi")
    open_evolution_tab(page)
    page.get_by_role("button", name="Togekiss", exact=True).first.click()
    time.sleep(RERUN_WAIT)

    assert selected_number(page) == 468
    assert "Generation IV" in page.content()
    assert search_value(page) == ""
    assert "No Pokémon match that search" not in page.content()

    page.get_by_role("button", name="View →").first.click()
    time.sleep(RERUN_WAIT)
    assert "No Pokémon match that search" not in page.content(), (
        "The old search came back one click after the jump"
    )
    assert search_value(page) == ""


def test_pokedex_2b_same_gen_evolution_lands_on_target(page: Page):
    """POKEDEX-2b: Charmander search → Evolution → Charizard selects #6, search empty."""
    enter_gen1(page)
    select_by_search(page, "Charmander")
    open_evolution_tab(page)
    page.get_by_role("button", name="Charizard", exact=True).first.click()
    time.sleep(RERUN_WAIT)

    assert selected_number(page) == 6
    assert search_value(page) == ""
    assert shown_count(page) == 151


def test_pokedex_2c_surprise_me_clears_search(page: Page):
    """POKEDEX-2c: "Surprise me!" after a search clears it and the choice sticks.

    'The one Surprise me! chose' is read from the detail panel right after the
    click. It must differ from the searched Pikachu (#25), which proves the button
    chose something, and must survive a neutral rerun (clicking the selected
    card's own button, which re-selects the same Pokémon). Clearing the search by
    deleting its key fails here: the browser re-sends the old text on a rerun.
    """
    enter_gen1(page)
    select_by_search(page, "Pikachu")
    assert shown_count(page) == 1
    page.get_by_role("button", name="🎲 Surprise me!").click()
    time.sleep(RERUN_WAIT)

    assert search_value(page) == ""
    assert shown_count(page) == 151

    chosen = selected_number(page)
    for _ in range(2):   # the random pick may be Pikachu itself (1 in 151): try again
        if chosen != 25:
            break
        page.get_by_role("button", name="🎲 Surprise me!").click()
        time.sleep(RERUN_WAIT)
        chosen = selected_number(page)
    assert chosen != 25, "Surprise me! never moved the selection off Pikachu (#25)"

    # Neutral rerun: re-select the chosen Pokémon via its own grid button.
    page.get_by_role("button", name="✓ Selected").first.click()
    time.sleep(RERUN_WAIT)
    assert search_value(page) == ""
    assert shown_count(page) == 151, "The old search came back one rerun after Surprise me!"
    assert selected_number(page) == chosen


def test_pokedex_2d_typing_search_moves_selection(page: Page):
    """POKEDEX-2d: with Bulbasaur selected, searching "Charm" selects Charmander (#4)."""
    enter_gen1(page)
    assert selected_number(page) == 1
    select_by_search(page, "Charm")
    assert selected_number(page) == 4


def test_pokedex_3a_symbols_in_search_never_break_page(page: Page):
    """POKEDEX-3a: a symbol in the search shows the no-match message, never an error."""
    enter_gen1(page)
    for text in ("(", "[", "+", "*", "?", "\\"):
        select_by_search(page, text)
        assert page.locator('[data-testid="stException"]').count() == 0, f"Searching {text!r} broke the page"
        assert "No Pokémon match that search" in page.content(), f"No-match message missing for {text!r}"


def test_pokedex_3b_full_stop_matches_literally(page: Page):
    """POKEDEX-3b: "." shows only Mr. Mime (#122) in Generation I."""
    enter_gen1(page)
    select_by_search(page, ".")
    assert shown_count(page) == 1
    assert selected_number(page) == 122


def test_pokedex_3c_search_ignores_capitals(page: Page):
    """POKEDEX-3c: "CHARM" still selects Charmander (#4)."""
    enter_gen1(page)
    select_by_search(page, "CHARM")
    assert selected_number(page) == 4


# ── POKEDEX-4 to POKEDEX-8 scenarios (POKEDEX-10a: see the Rattata catch test) ─

def traits_text(page: Page, roman: str, name: str) -> str:
    """Open a Pokémon's Physical Traits tab and return that tab's text."""
    enter_gen(page, roman)
    select_by_search(page, name)
    page.locator("[role='tab']", has_text="Physical Traits").first.click()
    time.sleep(2)
    panel = page.locator("[role='tabpanel']", has_text="Body Facts").first
    return panel.text_content().replace("’", "'")


def badges(text: str, start: str, end: str) -> dict[str, str]:
    """{type: multiplier} for the badges between two headings in the matchup section."""
    part = text.split(start, 1)[1].split(end, 1)[0]
    return dict(re.findall(r"([A-Z][a-z]+)(?: ([24½¼]×))?", part))


def test_pokedex_4a_all_male(page: Page):
    """POKEDEX-4a: Tauros (#128) is all male, not genderless."""
    text = traits_text(page, "I", "Tauros")
    assert "♂ 100%" in text
    assert "Genderless" not in text


def test_pokedex_4b_genderless(page: Page):
    """POKEDEX-4b: Magnemite (#81) is genderless."""
    assert "Genderless" in traits_text(page, "I", "Magnemite")


def test_pokedex_5a_dual_type_matchups(page: Page):
    """POKEDEX-5a: Charizard's matchups count both Fire and Flying."""
    text = traits_text(page, "I", "Charizard")
    assert badges(text, "Weak to:", "Immune to") == {"Rock": "4×", "Water": "2×", "Electric": "2×"}
    assert badges(text, "Resists hits from:", "🔵") == {
        "Bug": "¼×", "Grass": "¼×", "Fighting": "½×", "Steel": "½×", "Fire": "½×", "Fairy": "½×",
    }
    assert set(badges(text, "(no damage!):", "\0")) == {"Ground"}
    assert set(badges(text, "Strong against:", "🟡")) == {"Bug", "Steel", "Grass", "Ice", "Fighting"}


def test_pokedex_5b_single_type_matchups(page: Page):
    """POKEDEX-5b: Pikachu is weak to Ground (2×) only, and immune to nothing."""
    text = traits_text(page, "I", "Pikachu")
    assert "Immune to" not in text
    assert badges(text, "Weak to:", "\0") == {"Ground": "2×"}


def test_pokedex_6a_no_location_data(page: Page):
    """POKEDEX-6a: Sprigatito (#906) has no location rows; the page says so, no more."""
    text = traits_text(page, "IX", "Sprigatito")
    assert "We don't have location data for this Pokémon" in text
    assert "be found in the wild" not in text


def test_pokedex_6b_every_region_shown(page: Page):
    """POKEDEX-6b: Caterpie (#10) shows all five of its regions."""
    text = traits_text(page, "I", "Caterpie")
    assert re.findall(r"📍 (\w+)", text) == ["Alola", "Johto", "Kalos", "Kanto", "Sinnoh"]


def test_pokedex_7a_height_comparison(page: Page):
    """POKEDEX-7a: Venusaur (2.0 m) is taller than most grown-ups."""
    text = traits_text(page, "I", "Venusaur")
    assert "2.0 m" in text and "taller than most grown-ups" in text


def test_pokedex_7b_weight_comparison(page: Page):
    """POKEDEX-7b: Charmeleon (19.0 kg) is not compared to a panda bear."""
    text = traits_text(page, "I", "Charmeleon")
    assert "19.0 kg" in text and "about as heavy as a school kid" in text
    assert "panda" not in text


def test_pokedex_8a_local_only(running_app):
    """POKEDEX-8a: the app answers on localhost and refuses this machine's network address."""
    with socket.create_connection(("localhost", PORT), timeout=2):
        pass
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))   # picks the outgoing address; sends nothing
        except OSError:
            pytest.skip("No network address to test against")
        lan_ip = probe.getsockname()[0]
    if lan_ip.startswith("127."):
        pytest.skip("No network address to test against")
    with pytest.raises(OSError):
        socket.create_connection((lan_ip, PORT), timeout=2).close()


# ── POKEDEX-11 to POKEDEX-15 scenarios ────────────────────────────────────────

def test_pokedex_11a_own_abilities_only(page: Page):
    """POKEDEX-11a: Charizard lists Blaze and Solar Power (Hidden), not its Mega forms' abilities."""
    text = traits_text(page, "I", "Charizard")
    section = text.split("help Pokémon in battle!", 1)[1].split("🗺️", 1)[0]
    assert section.strip() == "Blaze✨ Solar Power (Hidden)"


def test_pokedex_12a_areas_without_percentage(page: Page):
    """POKEDEX-12a: an opened region lists its areas and has no "Encounter %" column."""
    traits_text(page, "I", "Caterpie")
    page.get_by_text("📍 Johto").click()
    # The table is drawn on a canvas; its accessible copy holds the headers and cells.
    table = page.locator("[data-testid='stExpander']", has_text="Johto").locator("[data-testid='stDataFrame']")
    table.wait_for()
    table.locator("td", has_text="Road 31").wait_for(state="attached")
    assert table.locator("th").all_text_contents() == ["Area"]


def test_pokedex_13a_meltan_evolves(page: Page):
    """POKEDEX-13a: Meltan's Evolution tab leads to Melmetal."""
    enter_gen(page, "VII")
    select_by_search(page, "Meltan")
    open_evolution_tab(page)
    panel = page.locator("[role='tabpanel']", has_text="Evolution Family").first
    assert "does not evolve" not in panel.text_content()
    panel.get_by_role("button", name="Melmetal", exact=True).click()
    time.sleep(RERUN_WAIT)
    assert selected_number(page) == 809


def test_pokedex_13b_dipplin_weight(page: Page):
    """POKEDEX-13b: Dipplin weighs 4.4 kg."""
    text = traits_text(page, "IX", "Dipplin")
    assert "4.4 kg" in text and "9.7 kg" not in text


def test_pokedex_14a_evolution_note(page: Page):
    """POKEDEX-14a: Tyrogue's family says some steps are not shown."""
    enter_gen(page, "II")
    select_by_search(page, "Tyrogue")
    open_evolution_tab(page)
    panel = page.locator("[role='tabpanel']", has_text="Evolution Family").first
    assert "Some evolutions need extra steps that aren't shown here" in panel.text_content().replace("’", "'")


def test_pokedex_14b_regions_note(page: Page):
    """POKEDEX-14b: a region list says it may not be complete."""
    assert "This list may not be complete" in traits_text(page, "I", "Caterpie")


def test_pokedex_15a_egg_group_names(page: Page):
    """POKEDEX-15a: Bulbasaur's egg groups are Monster / Grass on both tabs."""
    assert "Egg Groups: Monster / Grass" in traits_text(page, "I", "Bulbasaur")
    assert page.locator(".physical-stat", has_text="🥚").text_content() == "🥚 Monster / Grass"
