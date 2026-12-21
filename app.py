import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).parent))
from db import get_con, TYPE_COLORS, TYPE_ORDER

st.set_page_config(
    page_title="Pokédex",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CDN = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon"

# ── Game registry ─────────────────────────────────────────────────────────────
GAMES = {
    1: {"title": "Generation I",    "subtitle": "Red · Blue · Yellow",
        "starters": [1, 4, 7],      "legendary": 150,  "accent": "#C62828"},
    2: {"title": "Generation II",   "subtitle": "Gold · Silver · Crystal",
        "starters": [152, 155, 158], "legendary": 249,  "accent": "#F9A825"},
    3: {"title": "Generation III",  "subtitle": "Ruby · Sapphire · Emerald",
        "starters": [252, 255, 258], "legendary": 384,  "accent": "#2E7D32"},
    4: {"title": "Generation IV",   "subtitle": "Diamond · Pearl · Platinum",
        "starters": [387, 390, 393], "legendary": 483,  "accent": "#1565C0"},
    5: {"title": "Generation V",    "subtitle": "Black · White",
        "starters": [495, 498, 501], "legendary": 643,  "accent": "#37474F"},
    6: {"title": "Generation VI",   "subtitle": "X · Y",
        "starters": [650, 653, 656], "legendary": 716,  "accent": "#4527A0"},
    7: {"title": "Generation VII",  "subtitle": "Sun · Moon",
        "starters": [722, 725, 728], "legendary": 791,  "accent": "#E65100"},
    8: {"title": "Generation VIII", "subtitle": "Sword · Shield",
        "starters": [810, 813, 816], "legendary": 888,  "accent": "#0277BD"},
    9: {"title": "Generation IX",   "subtitle": "Scarlet · Violet",
        "starters": [906, 909, 912], "legendary": 1007, "accent": "#6A1B9A"},
}

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Game selection cards ── */
.game-card {
    position: relative;
    border-radius: 16px;
    overflow: hidden;
    padding: 18px 14px 14px;
    text-align: center;
    margin-bottom: 8px;
    transition: transform 0.18s, box-shadow 0.18s;
    border: 2px solid transparent;
    min-height: 220px;
    display: flex;
    flex-direction: column;
    align-items: center;
}
.game-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.5);
}
/* Legendary art — absolute-positioned behind everything */
.game-card .cover-art {
    position: absolute;
    right: -12px;
    bottom: -8px;
    width: 160px;
    height: 160px;
    background-size: contain;
    background-repeat: no-repeat;
    background-position: bottom right;
    opacity: 0.18;
    pointer-events: none;
}
/* Foreground content sits above the art */
.game-card .card-content {
    position: relative;
    z-index: 1;
    width: 100%;
}
.game-title {
    font-size: 1.05rem;
    font-weight: 800;
    letter-spacing: 0.03em;
    margin-bottom: 2px;
}
.game-subtitle {
    font-size: 0.75rem;
    color: #ccc;
    margin-bottom: 10px;
}
.game-count {
    display: inline-block;
    background: rgba(0,0,0,0.35);
    border-radius: 20px;
    padding: 2px 12px;
    font-size: 0.75rem;
    color: #ddd;
    margin-top: 8px;
    backdrop-filter: blur(4px);
}
.starter-row { display: flex; justify-content: center; gap: 6px; }
.starter-row img { image-rendering: pixelated; }

/* ── Pokédex detail panel ── */
.type-badge {
    display: inline-block;
    padding: 4px 16px;
    border-radius: 20px;
    font-size: 0.9rem;
    font-weight: 700;
    margin-right: 6px;
    color: white;
    text-shadow: 0 1px 2px rgba(0,0,0,0.4);
}
.stat-row { display: flex; align-items: center; margin-bottom: 5px; }
.stat-label {
    width: 52px; font-weight: 600; color: #aaa; font-size: 0.8rem;
    text-align: right; margin-right: 10px; flex-shrink: 0;
}
.stat-bar-bg {
    flex: 1; background: #2a2a2a; border-radius: 8px;
    height: 12px; overflow: hidden;
}
.stat-bar-fill { height: 100%; border-radius: 8px; }
.stat-val {
    width: 36px; text-align: right; font-size: 0.85rem;
    font-weight: 700; margin-left: 8px; flex-shrink: 0;
}
.flavor-text {
    font-size: 1.05rem; line-height: 1.6; color: #e8e8e8;
    border-left: 4px solid #EE8130;
    padding-left: 14px; margin: 12px 0 18px 0;
}
.physical-stat {
    display: inline-block; background: #1e2128;
    border-radius: 12px; padding: 6px 14px;
    margin-right: 8px; font-size: 0.9rem;
}

/* ── Card grid cells — uniform spreadsheet-style ── */
.poke-cell {
    background: #1a1d23;
    border: 1px solid #2e3038;
    border-radius: 8px;
    padding: 8px 4px 6px;
    text-align: center;
    /* Fixed height so every cell is identical */
    min-height: 148px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    gap: 3px;
    margin-bottom: 2px;
}
.poke-cell.selected {
    border-width: 2px;
    background: #1e2430;
}
/* Fixed-size image box — all sprites same visual footprint */
.poke-img-box {
    width: 68px;
    height: 68px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.poke-img-box img {
    max-width: 68px;
    max-height: 68px;
    image-rendering: pixelated;
}
.poke-num  { font-size: 0.62rem; color: #777; font-weight: 600; }
.poke-name { font-size: 0.7rem;  color: #eee; font-weight: 700; line-height: 1.2; }

/* Card buttons — visible on dark background */
div[data-testid="stVerticalBlock"] .stButton button {
    font-size: 0.7rem !important;
    padding: 3px 6px !important;
    border: 1px solid #3e4148 !important;
    background-color: #2a2d35 !important;
    color: #ccc !important;
    border-radius: 6px !important;
    width: 100% !important;
}
div[data-testid="stVerticalBlock"] .stButton button:hover {
    border-color: #EE8130 !important;
    color: #fff !important;
}
/* Primary (selected) card button — accent fill */
div[data-testid="stVerticalBlock"] .stButton button[kind="primary"] {
    background-color: var(--primary-color, #EE8130) !important;
    border-color: transparent !important;
    color: white !important;
    font-weight: 700 !important;
}
</style>
""", unsafe_allow_html=True)

con = get_con()


# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_all():
    df = con.sql("SELECT * FROM pokedex_full ORDER BY Number, Name").df()  # includes all columns incl. new traits fields
    df["_len"] = df["Name"].str.len()
    df = (df.sort_values(["Number", "_len"])
            .drop_duplicates(subset=["Number"])
            .drop(columns=["_len"])
            .reset_index(drop=True))
    return df

df_all = load_all()

# Pre-compute count per generation (post-dedup)
GEN_COUNTS = df_all.groupby("Generation").size().to_dict()


# ── Helpers ───────────────────────────────────────────────────────────────────
def type_badge(t: str, note: str = "") -> str:
    c = TYPE_COLORS.get(t, "#888")
    return f'<span class="type-badge" style="background:{c};">{t}{" " + note if note else ""}</span>'

def stat_color(v: int) -> str:
    if v >= 100: return "#5bde7a"
    if v >= 70:  return "#f7d02c"
    if v >= 45:  return "#EE8130"
    return "#C22E28"

def stat_bar(label: str, val: int) -> str:
    pct = min(int(val / 255 * 100), 100)
    c = stat_color(val)
    return (
        f'<div class="stat-row">'
        f'<div class="stat-label">{label}</div>'
        f'<div class="stat-bar-bg"><div class="stat-bar-fill" style="width:{pct}%;background:{c};"></div></div>'
        f'<div class="stat-val" style="color:{c};">{val}</div>'
        f'</div>'
    )


# ── Physical Traits helpers ───────────────────────────────────────────────────

# POKEDEX-7a/7b: each label must be true for every value in its range.
HEIGHT_COMPS = [
    (0.3,  "no taller than a school ruler 📏"),
    (0.6,  "shorter than a toddler 👶"),
    (1.0,  "about as tall as a small child 🧒"),
    (1.4,  "about as tall as a school kid 🧑"),
    (1.7,  "about as tall as a grown-up 🧍"),
    (2.5,  "taller than most grown-ups 🧍"),
    (5.0,  "taller than a door 🚪"),
    (10.0, "taller than a double-decker bus 🚌"),
    (float("inf"), "taller than a 3-story building 🏢"),
]
WEIGHT_COMPS = [
    (1,    "no heavier than a big bottle of water 💧"),
    (5,    "about as heavy as a cat or kitten 🐱"),
    (15,   "about as heavy as a small dog 🐶"),
    (40,   "about as heavy as a school kid 🧒"),
    (100,  "about as heavy as a teenager or grown-up 🧍"),
    (500,  "about as heavy as a pony or horse 🐴"),
    (1000, "about as heavy as a big cow or bull 🐂"),
    (float("inf"), "heavier than most things you know 🏔️"),
]
GROWTH_ICONS = {
    "Erratic": "⚡⚡ Very Fast", "Fast": "⚡ Fast",
    "Medium Fast": "➡️ Medium", "Medium Slow": "🐾 Medium Slow",
    "Slow": "🐢 Slow", "Fluctuating": "🔀 Fluctuating",
}
CATCH_LABELS = [
    (30,  "💀 Very Hard"),
    (75,  "⭐ Hard"),
    (150, "⭐⭐ Medium"),
    (200, "⭐⭐⭐ Easy"),
    (255, "⭐⭐⭐⭐⭐ Very Easy"),
]
HAPPINESS_LABELS = [
    (50,  "😤 Grumpy — needs lots of love to warm up"),
    (100, "😐 Neutral — fairly content from the start"),
    (256, "😊 Happy — loves its new trainer right away!"),
]
COLOR_SWATCHES = {
    "Black": "#333", "Blue": "#4a7fc1", "Brown": "#8B5E3C", "Gray": "#999",
    "Green": "#4CAF50", "Pink": "#F48FB1", "Purple": "#9C27B0", "Red": "#E53935",
    "White": "#eee", "Yellow": "#F9A825",
}


def _compare(val: float, table: list) -> str:
    for threshold, label in table:
        if val <= threshold:
            return label
    return table[-1][1]


def _catch_label(rate: int) -> str:
    # POKEDEX-10a: the score is not a chance (health and the ball used matter too)
    for threshold, label in CATCH_LABELS:
        if rate <= threshold:
            break
    return f"{label} — Score: {rate} out of 255"


def _happiness_label(val: int) -> str:
    for threshold, label in HAPPINESS_LABELS:
        if val < threshold:
            return label
    return HAPPINESS_LABELS[-1][1]


def _gender_html(rate: int) -> str:
    if rate == -1:
        return '<span style="color:#aaa;font-size:1rem;">⚲ Genderless</span>'
    f_pct = rate / 8 * 100
    m_pct = 100 - f_pct
    f_bar = f'<div style="height:10px;border-radius:4px 0 0 4px;background:#F48FB1;width:{f_pct}%;display:inline-block;"></div>'
    m_bar = f'<div style="height:10px;border-radius:0 4px 4px 0;background:#6390F0;width:{m_pct}%;display:inline-block;"></div>'
    return (
        f'<div style="margin:6px 0 2px;">{f_bar}{m_bar}</div>'
        f'<span style="color:#F48FB1;">♀ {f_pct:.0f}%</span>'
        f'&nbsp;&nbsp;'
        f'<span style="color:#6390F0;">♂ {m_pct:.0f}%</span>'
    )


MULTIPLIER_LABELS = {4: "4×", 2: "2×", 0.5: "½×", 0.25: "¼×"}


def type_matchups(chart: dict, types: list[str]) -> tuple[list, dict, dict, list]:
    """POKEDEX-5a/5b: battle matchups that count every type a Pokémon has.

    `chart` maps a type to its (strong, weak, resist, immune) sets. The chart lists
    only non-neutral pairs, so a pair it does not list does normal (1×) damage.
    Returns (strong against, weak to {type: ×}, resists {type: ×}, immune to).
    """
    damage = {}
    for attacker in chart:
        damage[attacker] = 1.0
        for t in types:
            _, weak, resist, immune = chart[t]
            damage[attacker] *= (
                0 if attacker in immune else 2 if attacker in weak else 0.5 if attacker in resist else 1
            )
    strong = [t for t in chart if any(t in chart[own][0] for own in types)]
    # Strongest effect first: 4× before 2×, ¼× before ½×
    weak_to = {t: m for t, m in sorted(damage.items(), key=lambda kv: -kv[1]) if m > 1}
    resists = {t: m for t, m in sorted(damage.items(), key=lambda kv: kv[1]) if 0 < m < 1}
    return strong, weak_to, resists, [t for t, m in damage.items() if m == 0]


def _type_badges(types) -> str:
    """Badges for a list of types, or for a {type: multiplier} dict."""
    if not types:
        return '<span style="color:#666;">None</span>'
    if isinstance(types, dict):
        return " ".join(type_badge(t, MULTIPLIER_LABELS[m]) for t, m in types.items())
    return " ".join(type_badge(t) for t in types)


# POKEDEX-15a: the data holds internal egg group names; these are the names the games' fans know
EGG_GROUP_NAMES = {
    "Ground": "Field", "Plant": "Grass", "Humanshape": "Human-Like",
    "Indeterminate": "Amorphous", "No Eggs": "Undiscovered",
    "Water1": "Water 1", "Water2": "Water 2", "Water3": "Water 3",
}


def egg_groups_label(row) -> str:
    """'Monster / Grass' for a Pokémon row; '' when it has no egg group data."""
    groups = [row.get("EggGroup1"), row.get("EggGroup2")]
    return " / ".join(EGG_GROUP_NAMES.get(g, g) for g in groups if isinstance(g, str) and g)


def _section(title: str) -> None:
    st.markdown(
        f'<div style="margin:20px 0 8px;font-size:1rem;font-weight:800;'
        f'color:#EE8130;border-bottom:1px solid #2a2d33;padding-bottom:4px;">'
        f'{title}</div>',
        unsafe_allow_html=True,
    )


def render_traits_tab(row, sel_num: int) -> None:
    """Render the full Physical Traits tab content."""
    con = get_con()

    # Determine up-front whether we have any wild-encounter rows for this Pokémon.
    # CaptureRate exists in PokéAPI for every species (it's an internal game formula
    # value), but it is only shown when the data has a wild location. No rows means
    # the data is missing or there is none: we cannot tell which (POKEDEX-6a).
    wild_count = con.sql(
        f"SELECT COUNT(*) FROM raw_locations WHERE Number = {sel_num}"
    ).fetchone()[0]
    has_wild = wild_count > 0

    # ── Section 1: Body Facts ─────────────────────────────────────────────────
    _section("🔬 Body Facts")
    col_a, col_b = st.columns(2)

    with col_a:
        # Color swatch
        color_name = str(row.get("Color") or "Gray")
        swatch_bg  = COLOR_SWATCHES.get(color_name, "#888")
        swatch_fg  = "#000" if color_name in ("White", "Yellow") else "#fff"
        shape_name = str(row.get("Shape") or "Unknown")
        st.markdown(
            f'<div style="display:flex;gap:10px;align-items:center;margin-bottom:10px;">'
            f'<span style="background:{swatch_bg};color:{swatch_fg};padding:3px 14px;'
            f'border-radius:20px;font-weight:700;">{color_name}</span>'
            f'<span style="color:#aaa;">Body shape: <strong style="color:#eee;">{shape_name}</strong></span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        h = float(row["HeightM"])
        st.markdown(
            f'**📏 Height:** {h:.1f} m — *{_compare(h, HEIGHT_COMPS)}*'
        )

    with col_b:
        w = float(row["WeightKg"])
        st.markdown(
            f'**⚖️ Weight:** {w:.1f} kg — *{_compare(w, WEIGHT_COMPS)}*'
        )
        # Gender bar
        rate = int(row["GenderRate"])   # POKEDEX-4a/4b: 0 = all male, -1 = genderless
        st.markdown("**⚤ Gender:**")
        st.markdown(_gender_html(rate), unsafe_allow_html=True)

    # ── Section 2: Trainer Facts ──────────────────────────────────────────────
    _section("🎮 Trainer Facts")
    col_c, col_d = st.columns(2)

    with col_c:
        # Catch difficulty — only shown when the data has a wild location. Showing it
        # for Charizard, e.g., would imply it can be caught in the wild.
        st.markdown("**🎯 Catch Difficulty:**")
        if has_wild:
            catch = int(row.get("CaptureRate") or 0)
            catch_pct = min(catch / 255, 1.0)
            catch_color = "#5bde7a" if catch > 180 else "#f7d02c" if catch > 90 else "#EE8130" if catch > 30 else "#C22E28"
            st.markdown(
                f'<div style="background:#2a2a2a;border-radius:8px;height:12px;margin:4px 0;">'
                f'<div style="width:{catch_pct*100:.0f}%;height:100%;border-radius:8px;background:{catch_color};"></div>'
                f'</div>'
                f'<div style="font-size:0.85rem;color:#aaa;">{_catch_label(catch)}</div>'
                f'<div style="font-size:0.75rem;color:#666;margin-top:2px;">Higher = easier to catch</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="font-size:0.88rem;color:#888;font-style:italic;margin-top:4px;">'
                'Not shown, because we don\'t have wild location data for this Pokémon.'
                '</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # Base experience
        xp = int(row.get("BaseExperience") or 0)
        xp_pct = min(xp / 608, 1.0)
        st.markdown("**✨ XP Reward when defeated:**")
        st.markdown(
            f'<div style="background:#2a2a2a;border-radius:8px;height:12px;margin:4px 0;">'
            f'<div style="width:{xp_pct*100:.0f}%;height:100%;border-radius:8px;background:#7C4DFF;"></div>'
            f'</div>'
            f'<div style="font-size:0.85rem;color:#aaa;">{xp} XP — '
            f'{"lots of XP! 🏆" if xp > 200 else "average XP" if xp > 80 else "low XP"}</div>'
            f'<div style="font-size:0.75rem;color:#666;margin-top:2px;">More XP = better reward for your team</div>',
            unsafe_allow_html=True,
        )

    with col_d:
        # Starting happiness
        happy = int(row.get("BaseHappiness") or 0)
        st.markdown("**😊 Starting Happiness:**")
        st.markdown(
            f'<div style="font-size:0.9rem;color:#eee;margin:4px 0;">{_happiness_label(happy)}</div>'
            f'<div style="font-size:0.75rem;color:#666;">Score: {happy}/255</div>',
            unsafe_allow_html=True,
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Growth rate
        growth = str(row.get("GrowthRate") or "Medium Fast")
        growth_icon = GROWTH_ICONS.get(growth, f"➡️ {growth}")
        st.markdown("**📈 Growth Rate (how fast it levels up):**")
        st.markdown(
            f'<div style="font-size:0.9rem;color:#eee;margin:4px 0;">{growth_icon}</div>',
            unsafe_allow_html=True,
        )

        # Egg groups
        groups = egg_groups_label(row)
        if groups:
            st.markdown(f"**🥚 Egg Groups:** {groups}")

    # ── Section 3: Abilities ──────────────────────────────────────────────────
    _section("⚡ Abilities")
    st.caption("Abilities are special powers that help Pokémon in battle!")

    abilities_df = con.sql(
        f"SELECT AbilityName, IsHidden FROM raw_abilities WHERE Number = {sel_num} ORDER BY IsHidden"
    ).df()

    if abilities_df.empty:
        st.markdown("*No ability data available.*")
    else:
        badges_html = ""
        for _, ab in abilities_df.iterrows():
            name = str(ab["AbilityName"])
            is_hidden = str(ab["IsHidden"]).lower() == "true"
            if is_hidden:
                badges_html += (
                    f'<span style="background:#F9A825;color:#000;padding:4px 16px;'
                    f'border-radius:20px;font-weight:700;margin-right:8px;margin-bottom:6px;'
                    f'display:inline-block;">✨ {name} (Hidden)</span>'
                )
            else:
                badges_html += (
                    f'<span style="background:#2E7D32;color:#fff;padding:4px 16px;'
                    f'border-radius:20px;font-weight:700;margin-right:8px;margin-bottom:6px;'
                    f'display:inline-block;">{name}</span>'
                )
        st.markdown(f'<div style="margin:6px 0;">{badges_html}</div>', unsafe_allow_html=True)

    # ── Section 4: Where to Find It ───────────────────────────────────────────
    _section("🗺️ Where to Find It")

    locs_df = con.sql(
        f"SELECT Region, AreaName FROM raw_locations "
        f"WHERE Number = {sel_num} ORDER BY Region, AreaName"
    ).df()

    if locs_df.empty:
        # POKEDEX-6a: no rows means no data, not "can't be found in the wild"
        st.info("🗺️ We don't have location data for this Pokémon.")
    else:
        regions = locs_df["Region"].unique()
        # POKEDEX-6b: show every region, in rows of three
        region_cols = []
        for _ in range(0, len(regions), 3):
            region_cols += st.columns(3)
        for col, region in zip(region_cols, regions):
            with col:
                # POKEDEX-12a: areas only; EncounterRate in the data is too high on many rows
                region_data = locs_df[locs_df["Region"] == region][["AreaName"]]
                with st.expander(f"📍 {region} ({len(region_data)} areas)"):
                    st.dataframe(
                        region_data.rename(columns={"AreaName": "Area"}),
                        use_container_width=True, hide_index=True,
                    )

        # POKEDEX-14b
        st.caption("This list may not be complete.")

    # ── Section 5: Type Battle Info ───────────────────────────────────────────
    _section("⚔️ Type Battle Info")
    # POKEDEX-5a/5b: combine both types here; the pokemon_traits view uses Type1 only
    chart = {
        name: tuple(set((types or "").split(";")) - {""} for types in lists)
        for name, *lists in con.sql(
            "SELECT TypeName, StrongAgainst, WeakAgainst, ResistantTo, ImmuneFrom "
            "FROM raw_type_attrs ORDER BY TypeName"
        ).fetchall()
    }

    type1 = str(row.get("Type1") or "")
    type2 = str(row.get("Type2") or "")
    type_desc = f"{type1}" + (f" / {type2}" if type2 else "")
    st.caption(f"How {row['Name']}'s **{type_desc}** type performs in battles:")

    own_types = [t for t in (type1, type2) if t]
    if own_types and all(t in chart for t in own_types):
        strong, weak, resist, immune = type_matchups(chart, own_types)
        col_e, col_f = st.columns(2)
        with col_e:
            st.markdown("🔴 **Strong against:**")
            st.markdown(_type_badges(strong), unsafe_allow_html=True)
            st.markdown("<br>🟡 **Resists hits from:**", unsafe_allow_html=True)
            st.markdown(_type_badges(resist), unsafe_allow_html=True)
        with col_f:
            st.markdown("🔵 **Weak to:**")
            st.markdown(_type_badges(weak), unsafe_allow_html=True)
            if immune:
                st.markdown("<br>⚫ **Immune to (no damage!):**", unsafe_allow_html=True)
                st.markdown(_type_badges(immune), unsafe_allow_html=True)
    else:
        st.markdown("*Type battle data not available.*")

# POKEDEX-1a/1c: these national dex numbers (late Gen IX — Paradox Pokémon,
# Miraidon, Ogerpon, Terapagos, Pecharunt, etc.) have no file in the upstream
# showdown/ animated-gif set (HEAD → 404, measured 2026-12-20), even though
# their static sprite exists. 1001–1004 and 1014–1016 do have one (200).
# Streamlit's HTML sanitizer strips onerror handlers from unsafe_allow_html markup,
# so a client-side fallback doesn't work — swap to the static sprite for these ids at render time instead.
NO_SHOWDOWN_GIF = frozenset({
    990, 991, 992, 993, 994, 995,
    1006, 1008, 1010, 1017,
    1022, 1023, 1024, 1025,
})

def gif_url(pokemon_id: int) -> str:
    if pokemon_id in NO_SHOWDOWN_GIF:
        return f"{CDN}/{pokemon_id}.png"
    return f"{CDN}/other/showdown/{pokemon_id}.gif"

def artwork_url(pokemon_id: int) -> str:
    return f"{CDN}/other/official-artwork/{pokemon_id}.png"


# ── Evolution tab ─────────────────────────────────────────────────────────────

# Friendly emoji for evolution items so the trigger labels pop for kids.
_ITEM_EMOJI = {
    "thunder-stone": "⚡", "water-stone": "💧", "fire-stone": "🔥",
    "leaf-stone": "🍃", "moon-stone": "🌙", "sun-stone": "☀️",
    "shiny-stone": "✨", "dusk-stone": "🌑", "dawn-stone": "🌅",
    "ice-stone": "❄️", "oval-stone": "🥚", "black-augurite": "🪨",
    "kings-rock": "👑", "metal-coat": "⚙️", "dragon-scale": "🐉",
    "razor-claw": "🪝", "razor-fang": "🦷", "deep-sea-tooth": "🦈",
    "deep-sea-scale": "🐚", "protector": "🛡️", "electirizer": "🔌",
    "magmarizer": "🌋", "up-grade": "💾", "dubious-disc": "💿",
    "reaper-cloth": "🧵", "prism-scale": "🌈", "sachet": "🌸",
    "whipped-dream": "🍰", "tart-apple": "🍏", "sweet-apple": "🍎",
    "cracked-pot": "🫖", "chipped-pot": "🫖",
}


def _nice(slug: str) -> str:
    return slug.replace("-", " ").title()


def _evo_condition_label(e: dict) -> str:
    """Build a kid-readable trigger label for one evolution edge dict."""
    parts: list[str] = []

    if e["min_level"] is not None:
        parts.append(f"Lv {e['min_level']}")
    if e["trigger_item"]:
        parts.append(f"{_ITEM_EMOJI.get(e['trigger_item'], '💎')} {_nice(e['trigger_item'])}")
    if e["trigger"] == "trade":
        parts.append("🔄 Trade")
    if e["held_item"]:
        parts.append(f"💼 hold {_nice(e['held_item'])}")
    if e["known_move"]:
        parts.append(f"📘 knows {_nice(e['known_move'])}")
    if e["min_happiness"] is not None:
        parts.append("❤️ Friendship")
    if e["location"]:
        parts.append(f"📍 {_nice(e['location'])}")
    if e["time_of_day"] == "day":
        parts.append("☀️ Day")
    elif e["time_of_day"] == "night":
        parts.append("🌙 Night")

    if not parts:
        parts.append(_nice(e["trigger"]) if e["trigger"] else "Evolves")
    return " · ".join(parts)


def render_evolution_tab(row, sel_num: int) -> None:
    """Render the clickable, animated evolution family tree for sel_num."""
    from collections import defaultdict, deque

    con = get_con()
    _section("🔗 Evolution Family")

    cid_row = con.sql(
        f"SELECT chain_id FROM raw_evolution "
        f"WHERE species_id = {sel_num} OR evolves_into_id = {sel_num} LIMIT 1"
    ).fetchone()

    # No edge references this Pokémon → it doesn't evolve.
    if cid_row is None:
        st.markdown(
            f'<div style="text-align:center;margin:18px 0;">'
            f'<img src="{gif_url(sel_num)}" width="120" style="image-rendering:pixelated;"/>'
            f'<div style="margin-top:8px;color:#ccc;font-size:1.05rem;">'
            f'🚫 <strong>{row["Name"]}</strong> does not evolve.</div>'
            f'<div style="color:#777;font-size:0.85rem;">It stays just the way it is!</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        return

    cid = int(cid_row[0])
    raw = con.sql(
        "SELECT species_id, evolves_into_id, trigger, min_level, min_happiness, "
        "trigger_item, time_of_day, location, held_item, known_move "
        f"FROM raw_evolution WHERE chain_id = {cid}"
    ).df()

    def _s(v) -> str:
        return v if isinstance(v, str) else ""

    def _i(v):
        return int(v) if pd.notna(v) else None

    edges = [{
        "species_id":      int(r["species_id"]),
        "evolves_into_id": int(r["evolves_into_id"]),
        "trigger":         _s(r["trigger"]),
        "min_level":       _i(r["min_level"]),
        "min_happiness":   _i(r["min_happiness"]),
        "trigger_item":    _s(r["trigger_item"]),
        "time_of_day":     _s(r["time_of_day"]),
        "location":        _s(r["location"]),
        "held_item":       _s(r["held_item"]),
        "known_move":      _s(r["known_move"]),
    } for _, r in raw.iterrows()]

    # Build adjacency, find the root (a species never reached by evolution).
    children: dict[int, list[dict]] = defaultdict(list)
    parents, all_children = set(), set()
    for e in edges:
        children[e["species_id"]].append(e)
        parents.add(e["species_id"])
        all_children.add(e["evolves_into_id"])
    root = next((s for s in parents if s not in all_children), edges[0]["species_id"])

    # Breadth-first into depth levels; remember the edge that produced each node.
    level_nodes: dict[int, list[int]] = defaultdict(list)
    edge_into: dict[int, dict] = {}
    visited = {root}
    q = deque([(root, 0)])
    while q:
        nid, depth = q.popleft()
        level_nodes[depth].append(nid)
        for ce in children.get(nid, []):
            child = ce["evolves_into_id"]
            if child not in visited:
                visited.add(child)
                edge_into[child] = ce
                q.append((child, depth + 1))

    st.caption("Tap any Pokémon to jump to it in the Pokédex! ✨")
    # POKEDEX-14a: shown on every family, because the data does not say which conditions it lacks
    st.caption("Some evolutions need extra steps that aren't shown here.")

    HILITE = "#F7D02C"
    for depth in sorted(level_nodes):
        nodes = level_nodes[depth]
        for col, nid in zip(st.columns(len(nodes)), nodes):
            with col:
                m = df_all[df_all["Number"] == nid]
                name = str(m.iloc[0]["Name"]) if len(m) else f"#{nid:04d}"
                gen = int(m.iloc[0]["Generation"]) if len(m) else None

                if nid in edge_into:
                    st.markdown(
                        f'<div style="text-align:center;color:#7fbfff;font-size:0.78rem;'
                        f'font-weight:700;margin-bottom:2px;line-height:1.2;">'
                        f'⬇ {_evo_condition_label(edge_into[nid])}</div>',
                        unsafe_allow_html=True,
                    )

                is_cur = nid == sel_num
                ring = (f"box-shadow:0 0 0 3px {HILITE};border-radius:14px;background:#ffffff14;"
                        if is_cur else "")
                st.markdown(
                    f'<div style="text-align:center;">'
                    f'<img src="{gif_url(nid)}" width="104" '
                    f'style="image-rendering:pixelated;padding:6px;{ring}"/>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                if st.button(("⭐ " + name) if is_cur else name,
                             key=f"evo_{cid}_{nid}", use_container_width=True,
                             disabled=(is_cur or gen is None)):
                    st.session_state["selected_gen"] = gen
                    st.session_state["selected_number"] = nid
                    st.session_state["_clear_search"] = True   # POKEDEX-2a/2b
                    st.session_state["_scroll_top"] = True
                    st.rerun()


# ── Session state defaults ────────────────────────────────────────────────────
if "selected_gen" not in st.session_state:
    st.session_state["selected_gen"] = None
if "selected_number" not in st.session_state:
    st.session_state["selected_number"] = None


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 1 — Game selection
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state["selected_gen"] is None:

    st.markdown(
        "<h1 style='text-align:center;margin-bottom:4px;'>📖 Pokédex</h1>"
        "<p style='text-align:center;color:#aaa;font-size:1.1rem;margin-bottom:32px;'>"
        "Pick your Pokémon game to get started!</p>",
        unsafe_allow_html=True,
    )

    # 3 columns × 3 rows
    gen_items = list(GAMES.items())
    for row_i in range(3):
        cols = st.columns(3, gap="medium")
        for col_i, col in enumerate(cols):
            gen = row_i * 3 + col_i + 1
            info = GAMES[gen]
            count = GEN_COUNTS.get(gen, 0)
            starters = info["starters"]
            accent = info["accent"]

            starter_imgs = "".join(
                f'<img src="{gif_url(s)}" width="72" style="image-rendering:pixelated;"/>'
                for s in starters
            )

            with col:
                leg_id = info["legendary"]
                art_url = f"{CDN}/other/official-artwork/{leg_id}.png"
                # Gradient: accent colour fading to dark, with legendary art watermark
                gradient = f"linear-gradient(145deg, {accent}33 0%, #0e1117 65%)"
                st.markdown(
                    f'<div class="game-card" style="background:{gradient};border-color:{accent};">'
                    f'<div class="cover-art" style="background-image:url(\'{art_url}\');"></div>'
                    f'<div class="card-content">'
                    f'<div class="game-title" style="color:{accent};">{info["title"]}</div>'
                    f'<div class="game-subtitle">{info["subtitle"]}</div>'
                    f'<div class="starter-row">{starter_imgs}</div>'
                    f'<div class="game-count">✨ {count} new Pokémon</div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"Explore {info['title']} →",
                             key=f"gen_{gen}",
                             use_container_width=True):
                    st.session_state["selected_gen"] = gen
                    st.session_state["selected_number"] = None
                    st.rerun()

    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# SCREEN 2 — Pokédex for selected generation
# ══════════════════════════════════════════════════════════════════════════════
gen = st.session_state["selected_gen"]
info = GAMES[gen]
accent = info["accent"]

# Filter to this generation only, sorted by Pokédex number
df = df_all[df_all["Generation"] == gen].sort_values("Number").reset_index(drop=True)

# Clear the search term on navigation that targets a specific Pokémon the current
# filter might hide, so the page never lands on an empty/wrong view:
#   • the active generation changed — e.g. a cross-gen evolution link (Togepi in
#     Gen II → Togekiss in Gen IV). The old gen's search would otherwise carry
#     over and hide every Pokémon in the new gen ("No Pokémon match that search").
#   • an explicit jump (evolution node, "Surprise me!") raised _clear_search, so
#     the chosen Pokémon is shown instead of snapping back to the filtered result.
# Done before the search widget is created so Streamlit permits the reset.
# Assign "" rather than deleting the key: a deleted key leaves the old text in
# the browser's input, which sends it back on the next rerun and re-applies the
# filter one click later (POKEDEX-2a/2b/2c). Assigning syncs the browser too.
gen_changed = st.session_state.get("_active_gen") != gen
clear_flag = st.session_state.pop("_clear_search", False)
if gen_changed or clear_flag:
    st.session_state["search_box"] = ""
st.session_state["_active_gen"] = gen

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    if st.button("← All Games", use_container_width=True):
        st.session_state["selected_gen"] = None
        st.session_state["selected_number"] = None
        st.rerun()

    st.markdown(
        f'<div style="color:{accent};font-weight:800;font-size:1.1rem;margin:8px 0 2px;">'
        f'{info["title"]}</div>'
        f'<div style="color:#aaa;font-size:0.85rem;margin-bottom:16px;">{info["subtitle"]}</div>',
        unsafe_allow_html=True,
    )

    search = st.text_input("🔍 Search", placeholder="e.g. Charizard", key="search_box")
    show_legendary = st.radio("Show", ["All", "Non-Legendary", "Legendary only"])

    if st.button("🎲 Surprise me!", use_container_width=True):
        st.session_state["selected_number"] = int(df.sample(1).iloc[0]["Number"])
        st.session_state["_clear_search"] = True   # POKEDEX-2c
        st.session_state["_scroll_top"] = True
        st.rerun()

# Apply search/legendary filter (generation is already locked)
df_view = df.copy()
if search:
    # POKEDEX-3a/3b/3c: plain text, not a regex, so "(" or "." is just a character
    df_view = df_view[df_view["Name"].str.contains(search, case=False, na=False, regex=False)]
if show_legendary == "Non-Legendary":
    df_view = df_view[~df_view["Legendary"]]
elif show_legendary == "Legendary only":
    df_view = df_view[df_view["Legendary"]]

if df_view.empty:
    st.warning("No Pokémon match that search. Try something else!")
    st.stop()

# POKEDEX-2d: resolve the selected Pokémon. When the current selection isn't in the filtered
# view (e.g. the user just typed a search), snap to the first visible result so
# the detail panel follows the search. Explicit jumps to a Pokémon outside the
# filter (evolution links, "Surprise me!") clear the search first — see above.
# Known limit (POKEDEX-2): the Legendary radio is not reset, so a "Surprise me!"
# pick that the radio hides still snaps to the first visible result here.
default_num = int(df_view.iloc[0]["Number"])
sel_num = st.session_state.get("selected_number") or default_num
if sel_num not in df_view["Number"].values:
    sel_num = default_num
st.session_state["selected_number"] = sel_num
row = df_view[df_view["Number"] == sel_num].iloc[0]

# ── Page header ───────────────────────────────────────────────────────────────
st.markdown(
    f'<h2 style="margin-bottom:4px;">'
    f'<span style="color:{accent};">{info["title"]}</span>'
    f'&nbsp;<span style="color:#888;font-size:1rem;font-weight:400;">{info["subtitle"]}</span>'
    f'</h2>'
    f'<p style="color:#aaa;margin-bottom:16px;">'
    f'#{int(df.iloc[0]["Number"]):04d} – #{int(df.iloc[-1]["Number"]):04d} · '
    f'{len(df_view):,} Pokémon shown</p>',
    unsafe_allow_html=True,
)

# Scroll to top whenever a new Pokémon is selected.
# Uses a counter token so the iframe content hash changes every click →
# Streamlit never reuses a cached iframe and the script always re-executes.
# Three firings (0 / 200 / 500 ms) catch any post-render DOM reflows.
# scrollTop = 0 (instant) instead of smooth — smooth can be interrupted.
if st.session_state.pop("_scroll_top", False):
    n = st.session_state.get("_scroll_n", 0) + 1
    st.session_state["_scroll_n"] = n
    components.html(
        f"<script>/* {n} */"
        "function _s(){{var e=window.parent.document.querySelector('[data-testid=\"stMain\"]');"
        "if(e)e.scrollTop=0;}}"
        "_s();setTimeout(_s,200);setTimeout(_s,500);"
        "</script>",
        height=0,
    )

# ── Detail panel — tabbed ────────────────────────────────────────────────────
with st.container(border=True):
    tab_overview, tab_traits, tab_evo = st.tabs(
        ["📋 Overview", "🏋️ Physical Traits", "🔗 Evolution"])

    # ── Overview tab (unchanged layout) ──────────────────────────────────────
    with tab_overview:
        art_col, info_col = st.columns([1, 1.7], gap="large")

        with art_col:
            st.image(row["ArtworkURL"], use_container_width=True)
            # POKEDEX-1a/1b/1c: still sprite for ids with no animated file
            st.markdown(
                f'<div style="text-align:center;margin-top:6px;">'
                f'<img src="{gif_url(int(row["Number"]))}" width="96" style="image-rendering:pixelated;"/>'
                f'<br><span style="font-size:0.75rem;color:#888;">Battle sprite</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        with info_col:
            leg_star = " ⭐" if row["Legendary"] else ""
            st.markdown(
                f'<span style="color:#888;font-size:1.1rem;font-weight:700;">#{int(row["Number"]):04d}</span>'
                f'<span style="color:#888;font-size:0.85rem;"> Gen {gen}{leg_star}</span>',
                unsafe_allow_html=True,
            )
            st.markdown(f"## {row['Name']}")

            badges = type_badge(row["Type1"])
            if row["Type2"]:
                badges += type_badge(row["Type2"])
            genus = row.get("Genus", "") or ""
            st.markdown(
                f'<span style="color:#bbb;font-style:italic;font-size:0.95rem;">{genus}</span>'
                f'<br>{badges}',
                unsafe_allow_html=True,
            )

            flavor = row.get("FlavorText", "") or ""
            if flavor:
                st.markdown(
                    f'<div class="flavor-text">"{flavor}"</div>',
                    unsafe_allow_html=True,
                )

            st.markdown(
                f'<div style="margin-bottom:14px;">'
                f'<span class="physical-stat">📏 {row["HeightM"]:.1f} m</span>'
                f'<span class="physical-stat">⚖️ {row["WeightKg"]:.1f} kg</span>'
                f'<span class="physical-stat">🥚 {egg_groups_label(row)}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            bars = "".join([
                stat_bar("HP",    int(row["HP"])),
                stat_bar("ATK",   int(row["Attack"])),
                stat_bar("DEF",   int(row["Defense"])),
                stat_bar("SpATK", int(row["SpAtk"])),
                stat_bar("SpDEF", int(row["SpDef"])),
                stat_bar("SPD",   int(row["Speed"])),
            ])
            tc = stat_color(int(row["TotalStats"]) // 6)
            bars += (f'<div style="margin-top:8px;font-size:0.82rem;color:#aaa;">'
                     f'Total: <strong style="color:{tc}">{int(row["TotalStats"])}</strong></div>')
            st.markdown(bars, unsafe_allow_html=True)

    # ── Physical Traits tab ───────────────────────────────────────────────────
    with tab_traits:
        render_traits_tab(row, int(row["Number"]))

    # ── Evolution tab ─────────────────────────────────────────────────────────
    with tab_evo:
        render_evolution_tab(row, int(row["Number"]))

# ── Card grid — uniform spreadsheet cells ─────────────────────────────────────
st.divider()
st.subheader(f"All {len(df_view):,} Pokémon — click any card to explore!")

COLS = 8
for chunk_start in range(0, len(df_view), COLS):
    chunk = df_view.iloc[chunk_start : chunk_start + COLS]
    cols = st.columns(COLS, gap="small")
    for col, (_, r) in zip(cols, chunk.iterrows()):
        with col:
            is_sel = int(r["Number"]) == sel_num
            cell_cls = "poke-cell selected" if is_sel else "poke-cell"
            border_color = accent if is_sel else "#2e3038"

            st.markdown(
                f'<div class="{cell_cls}" style="border-color:{border_color};">'
                f'<div class="poke-img-box">'   # POKEDEX-1a: sprite via gif_url
                f'<img src="{gif_url(int(r["Number"]))}"/>'
                f'</div>'
                f'<div class="poke-num">#{int(r["Number"]):04d}</div>'
                f'<div class="poke-name">{r["Name"]}</div>'
                f'{type_badge(r["Type1"])}'
                f'</div>',
                unsafe_allow_html=True,
            )

            btn_label = "✓ Selected" if is_sel else "View →"
            btn_type  = "primary"    if is_sel else "secondary"
            if st.button(btn_label, key=f"c_{int(r['Number'])}", type=btn_type,
                         use_container_width=True):
                st.session_state["selected_number"] = int(r["Number"])
                st.session_state["_scroll_top"] = True
                st.rerun()
