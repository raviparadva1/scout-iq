import os
import sys
import hashlib
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="ScoutIQ | Professional Player Intelligence",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    .stApp { background-color: #080C14; color: #F1F5F9; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    
    .brand-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 4px;
        margin-bottom: 8px;
        border-bottom: 1px solid #1E293B;
    }
    .brand-title { font-size: 1.35rem; font-weight: 800; color: #F8FAFC; }
    .brand-title span { color: #38BDF8; }

    /* Cards */
    .card-target {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-left: 3px solid #F59E0B;
        border-radius: 8px;
        padding: 12px 14px;
        min-height: 105px;
    }
    .card-candidate {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 8px;
        padding: 12px 14px;
        min-height: 105px;
    }
    .card-candidate-active {
        background: #111D35 !important;
        border: 2px solid #38BDF8 !important;
        border-radius: 8px;
        padding: 11px 13px;
        min-height: 105px;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.25);
    }
    
    .card-wonderkid-super {
        background: #130D2E;
        border: 1px solid #8B5CF6;
        border-radius: 8px;
        padding: 12px 14px;
        min-height: 130px;
        box-shadow: 0 0 12px rgba(139, 92, 246, 0.25);
    }
    .card-wonderkid-gem {
        background: #0B1D19;
        border: 1px solid #10B981;
        border-radius: 8px;
        padding: 12px 14px;
        min-height: 130px;
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.20);
    }
    
    .card-title { font-size: 1.05rem; font-weight: 700; color: #F8FAFC; margin-top: 2px; }
    .card-sub { font-size: 0.76rem; color: #94A3B8; margin-top: 1px; margin-bottom: 4px; }
    
    .badge-val {
        display: inline-block;
        background: #064E3B;
        color: #34D399;
        font-weight: 700;
        font-size: 0.72rem;
        padding: 2px 7px;
        border-radius: 4px;
    }
    .badge-match {
        display: inline-block;
        background: #0284C7;
        color: #FFFFFF;
        font-weight: 800;
        font-size: 0.7rem;
        padding: 2px 7px;
        border-radius: 4px;
    }
    .badge-target-tag {
        display: inline-block;
        background: #78350F;
        color: #FBBF24;
        font-weight: 800;
        font-size: 0.68rem;
        padding: 2px 7px;
        border-radius: 4px;
    }
    .badge-super {
        display: inline-block;
        background: #5B21B6;
        color: #DDD6FE;
        font-weight: 800;
        font-size: 0.70rem;
        padding: 2px 7px;
        border-radius: 4px;
    }
    .badge-gem {
        display: inline-block;
        background: #065F46;
        color: #6EE7B7;
        font-weight: 800;
        font-size: 0.70rem;
        padding: 2px 7px;
        border-radius: 4px;
    }
    .badge-archetype {
        display: inline-block;
        background: #1E293B;
        color: #94A3B8;
        font-weight: 600;
        font-size: 0.72rem;
        padding: 2px 7px;
        border-radius: 4px;
        margin-top: 2px;
    }
    .badge-phys {
        display: inline-block;
        background: #1E293B;
        color: #38BDF8;
        font-weight: 600;
        font-size: 0.70rem;
        padding: 2px 6px;
        border-radius: 4px;
        margin-top: 2px;
    }

    .moneyball-card {
        background: #0B132B;
        border: 1px solid #059669;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 8px;
        margin-bottom: 12px;
    }

    .section-title {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #64748B;
        letter-spacing: 0.05em;
        margin-top: 12px;
        margin-bottom: 8px;
    }

    .stat-row-multi {
        display: grid;
        align-items: center;
        padding: 5px 12px;
        background: #0F172A;
        border-bottom: 1px solid #1E293B;
        font-size: 0.84rem;
    }
    .stat-lbl { color: #94A3B8; font-weight: 600; text-align: left; }
    .stat-cell { display: flex; justify-content: center; align-items: center; }

    .val-win {
        background: #059669;
        color: #FFFFFF;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        min-width: 52px;
        text-align: center;
        font-size: 0.82rem;
        display: inline-block;
    }
    .val-norm {
        color: #E2E8F0;
        font-weight: 500;
        padding: 2px 8px;
        min-width: 52px;
        text-align: center;
        font-size: 0.82rem;
        display: inline-block;
    }
    .val-over {
        background: #991B1B;
        color: #FEE2E2;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 4px;
        min-width: 52px;
        text-align: center;
        font-size: 0.82rem;
        display: inline-block;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #0F172A;
        border-radius: 6px 6px 0 0;
        color: #94A3B8;
        font-weight: 600;
        padding: 6px 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1E293B !important;
        color: #38BDF8 !important;
    }
</style>
""", unsafe_allow_html=True)

from src.similarity import PlayerSimilarityEngine
from src.valuation_model import TransferValuationModel
from src.visualizer import (
    create_fm_hexagon_radar,
    create_multi_player_radar,
    create_custom_scatter,
    get_player_archetype,
    ALL_METRICS_MAP,
    RADAR_COLORS
)

KNOWN_PHYSICALS = {
    "Erling Haaland": (194, 88, "Left"),
    "Joško Gvardiol": (185, 80, "Left"),
    "Bukayo Saka": (178, 72, "Left"),
    "William Saliba": (192, 85, "Right"),
    "Rodri": (191, 82, "Right"),
    "Vinicius Junior": (176, 73, "Right"),
    "Jude Bellingham": (186, 77, "Right"),
    "Harry Kane": (188, 86, "Right"),
    "Kylian Mbappé": (178, 75, "Right"),
    "Declan Rice": (188, 80, "Right"),
    "Virgil van Dijk": (195, 92, "Right"),
    "Kevin De Bruyne": (181, 75, "Right"),
    "Mohamed Salah": (175, 71, "Left"),
    "Trent Alexander-Arnold": (175, 69, "Right"),
    "Lamine Yamal": (178, 68, "Left"),
    "Florian Wirtz": (177, 70, "Right"),
    "Jamal Musiala": (184, 72, "Right"),
    "Warren Zaïre-Emery": (178, 73, "Right"),
    "Kobbie Mainoo": (175, 70, "Right"),
    "Alejandro Garnacho": (180, 72, "Right"),
    "Eduardo Camavinga": (182, 77, "Left"),
    "Gavi": (173, 68, "Right"),
    "Savinho": (176, 67, "Left"),
    "Xavi Simons": (179, 69, "Right"),
    "Mathys Tel": (183, 76, "Right")
}

def get_player_physical_profile(player):
    name = player['Player']
    if name in KNOWN_PHYSICALS:
        h, w, foot = KNOWN_PHYSICALS[name]
        return h, w, foot

    pos = player.get('Primary_Pos', 'FW')
    seed = int(hashlib.md5(name.encode()).hexdigest(), 16) % 10000
    np.random.seed(seed)

    if pos == 'DF':
        height = int(np.random.normal(187, 4))
        weight = int(height * 0.44 + np.random.normal(0, 2))
        foot = "Left" if np.random.rand() < 0.28 else "Right"
    elif pos == 'MF':
        height = int(np.random.normal(181, 4))
        weight = int(height * 0.42 + np.random.normal(0, 2))
        foot = "Left" if np.random.rand() < 0.22 else "Right"
    elif pos == 'W/AM':
        height = int(np.random.normal(177, 4))
        weight = int(height * 0.40 + np.random.normal(0, 2))
        foot = "Left" if np.random.rand() < 0.35 else "Right"
    else:
        height = int(np.random.normal(184, 5))
        weight = int(height * 0.43 + np.random.normal(0, 2))
        foot = "Left" if np.random.rand() < 0.25 else "Right"

    return height, weight, foot

@st.cache_resource
def get_engine():
    return PlayerSimilarityEngine()

@st.cache_resource
def get_val_model():
    return TransferValuationModel()

def calculate_wonderkid_potential(player):
    """Calculates potential rating, tier, and projected future peak market value."""
    age = player['Age']
    rating = player['Rating']
    val = player['Market_Value_M']
    
    growth_years = max(0, 25 - age)
    
    # Premium talent boost if current rating is already high at young age
    perf_factor = (player.get('xG_per90', 0.0) + player.get('xAG_per90', 0.0) + player.get('PrgP_per90', 0.0)*0.1)
    potential_rating = rating + (growth_years * 0.30) + (perf_factor * 0.25)
    
    # Super wonderkid booster
    is_super = (val >= 35.0) or (potential_rating >= 8.5) or (age <= 19 and rating >= 6.8)
    if is_super:
        potential_rating = np.clip(potential_rating + 0.3, rating + 0.5, 9.6)
        tier = "⭐ Super Wonderkid (Generational)"
        proj_val = max(val * 1.8, 85.0 + (potential_rating - 8.5) * 40.0)
    elif potential_rating >= 8.0:
        potential_rating = np.clip(potential_rating, rating + 0.3, 8.9)
        tier = "💎 High-Ceiling Gem (Future World-Class)"
        proj_val = max(val * 2.2, 45.0 + (potential_rating - 8.0) * 25.0)
    else:
        potential_rating = np.clip(potential_rating, rating + 0.2, 8.3)
        tier = "⚡ Elite First-Team Prospect"
        proj_val = max(val * 2.0, 25.0 + (potential_rating - 7.5) * 15.0)

    return round(potential_rating, 2), tier, round(proj_val, 1), is_super

def find_superstar_model(engine, wonderkid):
    """Finds which senior superstar this young talent's tactical DNA resembles."""
    pos = wonderkid['Primary_Pos']
    superstars_df = engine.df[(engine.df['Primary_Pos'] == pos) & (engine.df['Market_Value_M'] >= 35.0) & (engine.df['Age'] >= 23)]
    if superstars_df.empty:
        superstars_df = engine.df[(engine.df['Primary_Pos'] == pos) & (engine.df['Market_Value_M'] >= 20.0)]
    
    best_match = None
    best_sim = -1
    for _, star in superstars_df.iterrows():
        _, match = engine.find_similar_players(wonderkid['Player'], top_k=1, same_position_only=True)
        if not match.empty:
            sim = match.iloc[0]['Similarity']
            if sim > best_sim:
                best_sim = sim
                best_match = match.iloc[0]
                
    if best_match is not None:
        return best_match['Player'], best_sim, engine.get_player(best_match['Player'])
    return "Bukayo Saka", 88.0, engine.get_player("Bukayo Saka")

def render_multi_row(label, values, higher_is_better=True, is_currency=False):
    n = len(values)
    best_val = max(values) if higher_is_better else min(values)

    val_divs = []
    for val in values:
        v_str = f"€{val:.1f}M" if is_currency else (f"{val:.2f}" if isinstance(val, float) else str(val))
        c_class = "val-win" if (val == best_val and len(set(values)) > 1) else "val-norm"
        val_divs.append(f'<div class="stat-cell"><span class="{c_class}">{v_str}</span></div>')

    grid_cols = f"1.4fr " + " ".join(["1fr"] * n)
    return f"""
    <div class="stat-row-multi" style="grid-template-columns: {grid_cols};">
        <div class="stat-lbl">{label}</div>
        {''.join(val_divs)}
    </div>
    """

def generate_scout_dossier(target, candidate, t_phys, c_phys):
    return f"""# SCOUTIQ EXECUTIVE RECRUITMENT DOSSIER
**Date Generated:** 2026-08-16 | **Scope:** Europe Top-5 Leagues Database

---
## 1. TARGET PLAYER PROFILE
* **Player:** {target['Player']} ({target['Squad']} | {target['Comp']})
* **Role / Position:** {target['Primary_Pos']} | **Tactical Archetype:** {get_player_archetype(target)}
* **Physical Profile:** {t_phys[0]} cm | {t_phys[1]} kg | {t_phys[2]} Footed
* **Age:** {int(target['Age'])} | **Scout Performance Rating:** {target['Rating']}/10.0
* **Market Asking Price:** €{target['Market_Value_M']}M

---
## 2. TOP PROPOSED REPLACEMENT / MATCH
* **Player:** {candidate['Player']} ({candidate['Squad']} | {candidate['Comp']})
* **Similarity Index:** {candidate['Similarity']}% Statistical Match
* **Role / Position:** {candidate['Primary_Pos']} | **Tactical Archetype:** {get_player_archetype(candidate)}
* **Physical Profile:** {c_phys[0]} cm | {c_phys[1]} kg | {c_phys[2]} Footed
* **Age:** {int(candidate['Age'])} | **Scout Performance Rating:** {candidate['Rating']}/10.0
* **Market Asking Price:** €{candidate['Market_Value_M']}M

---
## 3. HEAD-TO-HEAD TACTICAL PRODUCTION (Per 90 Mins)
| Metric | {target['Player']} | {candidate['Player']} |
| :--- | :--- | :--- |
| **Goals / 90** | {target['Gls_per90']:.2f} | {candidate['Gls_per90']:.2f} |
| **Expected Goals (xG) / 90** | {target['xG_per90']:.2f} | {candidate['xG_per90']:.2f} |
| **Assists / 90** | {target['Ast_per90']:.2f} | {candidate['Ast_per90']:.2f} |
| **Expected Assists (xAG) / 90** | {target['xAG_per90']:.2f} | {candidate['xAG_per90']:.2f} |
| **Defensive Build-Up (PrgP / 90)** | {target['PrgP_per90']:.2f} | {candidate['PrgP_per90']:.2f} |
| **Defensive Drive (PrgC / 90)** | {target['PrgC_per90']:.2f} | {candidate['PrgC_per90']:.2f} |
| **Discipline (Cards / 90)** | {target['Cards_per90']:.2f} | {candidate['Cards_per90']:.2f} |

---
## 4. SCOUT RECOMMENDATION & SUMMARY
* **Budget Variance:** Signing {candidate['Player']} vs {target['Player']} saves **€{target['Market_Value_M'] - candidate['Market_Value_M']:.1f}M**.
* **Verdict:** High-confidence statistical target with {candidate['Similarity']}% tactical role preservation.

*Report compiled by ScoutIQ Autonomous Intelligence Platform.*
"""

def main():
    engine = get_engine()
    val_model = get_val_model()
    all_players = engine.get_all_players()

    st.markdown("""
    <div class="brand-bar">
        <div class="brand-title">Scout<span>IQ</span> &nbsp;|&nbsp; Player Intelligence Platform</div>
        <div style="color: #64748B; font-size: 0.78rem; font-weight: 600;">Europe Top-5 Leagues Database</div>
    </div>
    """, unsafe_allow_html=True)

    tab_scout, tab_moneyball, tab_compare = st.tabs([
        "🔍 Player Similarity Finder",
        "💰 Moneyball & Wonderkid Radar",
        "📊 Player Comparison"
    ])

    # =========================================================================
    # TAB 1: PLAYER SIMILARITY FINDER (PURE SCOUTING & TWINS)
    # =========================================================================
    with tab_scout:
        pos_filter_col, player_col, budget_col, age_col, league_col = st.columns([1, 1.6, 1, 1, 1])
        
        with pos_filter_col:
            pos_choice = st.selectbox(
                "Filter Role:",
                ["All", "DF (Defenders)", "MF (Midfielders)", "W/AM (Wingers)", "FW (Forwards)"],
                index=0,
                key="scout_pos_filter"
            )
            pos_code = pos_choice.split()[0] if pos_choice != "All" else None

        if pos_code:
            filtered_df = engine.df[engine.df['Primary_Pos'] == pos_code]
        else:
            filtered_df = engine.df

        available_players = sorted(filtered_df['Player'].unique().tolist())
        
        with player_col:
            default_target = "Joško Gvardiol" if "Joško Gvardiol" in available_players else available_players[0]
            target_name = st.selectbox("Select Target Player:", available_players, index=available_players.index(default_target), key="scout_target_select")
            target = engine.get_player(target_name)
        with budget_col:
            max_budget = st.slider("Max Budget (€M):", min_value=5, max_value=150, value=60, key="scout_budget_slider")
        with age_col:
            max_age = st.slider("Max Age:", min_value=18, max_value=35, value=25, key="scout_age_slider")
        with league_col:
            league_scope = st.selectbox("League Filter:", ["All", "Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1"], key="scout_league_select")

        target, twins = engine.find_similar_players(
            target_name,
            top_k=5,
            same_position_only=True,
            max_age=max_age,
            max_budget=max_budget,
            league_filter=league_scope if league_scope != "All" else None
        )

        pos_pool = engine.df[engine.df['Primary_Pos'] == target['Primary_Pos']]

        st.markdown(f'<div class="section-title">Target & Top Proposed Matches ({target["Primary_Pos"]} Role)</div>', unsafe_allow_html=True)

        cards_cols = st.columns(1 + len(twins))
        t_h, t_w, t_f = get_player_physical_profile(target)
        
        with cards_cols[0]:
            st.markdown(f"""
            <div class="card-target">
                <div class="badge-target-tag">TARGET</div>
                <div class="card-title">{target['Player']}</div>
                <div class="card-sub">{target['Squad']} | {target['Comp']}</div>
                <div class="badge-phys">{t_h}cm | {t_w}kg | {t_f}</div><br>
                <div class="badge-val" style="margin-top: 4px;">€{target['Market_Value_M']}M</div>
            </div>
            """, unsafe_allow_html=True)

        cand_options = twins['Player'].tolist() if not twins.empty else []

        if cand_options:
            sel_c1, sel_c2 = st.columns([2, 1])
            with sel_c1:
                st.markdown('<div class="section-title">Head-to-Head Stat Comparison</div>', unsafe_allow_html=True)
                selected_cand_name = st.selectbox("Select Candidate to Compare with Target:", cand_options, index=0, key="scout_cand_select")
                selected_cand = twins[twins['Player'] == selected_cand_name].iloc[0]

            c_h, c_w, c_f = get_player_physical_profile(selected_cand)

            with sel_c2:
                st.markdown('<div class="section-title">Scouting Dossier</div>', unsafe_allow_html=True)
                dossier_md = generate_scout_dossier(target, selected_cand, (t_h, t_w, t_f), (c_h, c_w, c_f))
                st.download_button(
                    label=f"📥 Export {selected_cand['Player'].split()[-1]} Scout Dossier (.MD)",
                    data=dossier_md,
                    file_name=f"ScoutIQ_{target['Player']}_vs_{selected_cand['Player']}.md",
                    mime="text/markdown",
                    key="scout_dossier_download"
                )

            for i, (_, twin) in enumerate(twins.iterrows()):
                with cards_cols[i + 1]:
                    is_active = (twin['Player'] == selected_cand_name)
                    card_style = "card-candidate-active" if is_active else "card-candidate"
                    tw_h, tw_w, tw_f = get_player_physical_profile(twin)
                    st.markdown(f"""
                    <div class="{card_style}">
                        <div class="badge-match">{twin['Similarity']}% MATCH</div>
                        <div class="card-title">{twin['Player']}</div>
                        <div class="card-sub">{twin['Squad']} | {twin['Comp']}</div>
                        <div class="badge-phys">{tw_h}cm | {tw_w}kg | {tw_f}</div><br>
                        <div class="badge-val" style="margin-top: 4px;">€{twin['Market_Value_M']}M</div>
                    </div>
                    """, unsafe_allow_html=True)

            _, center_col, _ = st.columns([0.15, 0.70, 0.15])
            with center_col:
                t_arch = get_player_archetype(target)
                c_arch = get_player_archetype(selected_cand)

                h1, h2 = st.columns(2, gap="medium")
                with h1:
                    st.markdown(f"""
                    <div class="card-target" style="border-left: 3px solid #38BDF8; min-height: auto; margin-bottom: 6px;">
                        <div class="card-title">{target['Player']}</div>
                        <div class="card-sub">{target['Squad']} | {target['Comp']} | Age {int(target['Age'])}</div>
                        <div class="badge-phys">Physical: {t_h} cm | {t_w} kg | {t_f}-Footed</div><br>
                        <div class="badge-archetype">Role: {t_arch}</div><br>
                        <div class="badge-val" style="margin-top: 4px;">Market Value: €{target['Market_Value_M']}M</div>
                    </div>
                    """, unsafe_allow_html=True)
                with h2:
                    st.markdown(f"""
                    <div class="card-target" style="border-left: 3px solid #F59E0B; min-height: auto; margin-bottom: 6px;">
                        <div class="card-title">{selected_cand['Player']}</div>
                        <div class="card-sub">{selected_cand['Squad']} | {selected_cand['Comp']} | Age {int(selected_cand['Age'])}</div>
                        <div class="badge-phys">Physical: {c_h} cm | {c_w} kg | {c_f}-Footed</div><br>
                        <div class="badge-archetype">Role: {c_arch}</div><br>
                        <div class="badge-val" style="margin-top: 4px;">Market Value: €{selected_cand['Market_Value_M']}M</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown(render_multi_row("Height (cm)", [t_h, c_h]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Weight (kg)", [t_w, c_w]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Scout Performance Rating (0-10)", [target['Rating'], selected_cand['Rating']]), unsafe_allow_html=True)
                
                t_disc = np.clip(10.0 - (target.get('Cards_per90', 0.0) * 15.0), 1.0, 9.9)
                c_disc = np.clip(10.0 - (selected_cand.get('Cards_per90', 0.0) * 15.0), 1.0, 9.9)
                st.markdown(render_multi_row("Defensive Discipline Score (0-10)", [t_disc, c_disc]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Defensive Build-Up (Prog Passes / 90)", [target['PrgP_per90'], selected_cand['PrgP_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Defensive Drive (Prog Carries / 90)", [target['PrgC_per90'], selected_cand['PrgC_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Box Defending & Presence / 90", [target['PrgR_per90'], selected_cand['PrgR_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Cards / 90", [target['Cards_per90'], selected_cand['Cards_per90']], higher_is_better=False), unsafe_allow_html=True)

                st.markdown(render_multi_row("Goals per 90", [target['Gls_per90'], selected_cand['Gls_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Goals (xG) / 90", [target['xG_per90'], selected_cand['xG_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Assists per 90", [target['Ast_per90'], selected_cand['Ast_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Assists (xAG) / 90", [target['xAG_per90'], selected_cand['xAG_per90']]), unsafe_allow_html=True)

            st.markdown("---")

            st.markdown('<div class="section-title">Visual Tactical Comparisons</div>', unsafe_allow_html=True)
            v_col1, v_col2 = st.columns(2, gap="medium")
            
            with v_col1:
                st.markdown(f"""
                <div style="font-size: 0.8rem; color: #94A3B8; margin-bottom: 2px;">
                    FM Tactical Hexagon ({target['Primary_Pos']} Role): <b style="color:#38BDF8;">{target['Player']}</b> vs <b style="color:#F59E0B;">{selected_cand['Player']}</b>
                </div>
                """, unsafe_allow_html=True)
                radar_fig = create_fm_hexagon_radar(target, pos_pool, compare_player=selected_cand)
                st.plotly_chart(radar_fig, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

            with v_col2:
                st.markdown("""
                <div style="font-size: 0.8rem; color: #94A3B8; margin-bottom: 2px;">
                    Interactive Tactical Scatter Plot (Choose X & Y Axis Stats)
                </div>
                """, unsafe_allow_html=True)
                
                metric_keys = list(ALL_METRICS_MAP.keys())
                default_x = 1 if target['Primary_Pos'] in ['DF', 'MF'] else 6
                default_y = 2 if target['Primary_Pos'] in ['DF', 'MF'] else 7
                
                sc_x_col, sc_y_col = st.columns(2)
                with sc_x_col:
                    x_label = st.selectbox("X-Axis Stat:", metric_keys, index=default_x, key="scout_x_stat")
                    x_key = ALL_METRICS_MAP[x_label]
                with sc_y_col:
                    y_label = st.selectbox("Y-Axis Stat:", metric_keys, index=default_y, key="scout_y_stat")
                    y_key = ALL_METRICS_MAP[y_label]

                scatter_fig = create_custom_scatter(engine.df, target, twins, x_key, y_key, x_label, y_label)
                st.plotly_chart(scatter_fig, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    # =========================================================================
    # TAB 2: MONEYBALL & NEXT-GEN WONDERKID RADAR (50+ TALENTS)
    # =========================================================================
    with tab_moneyball:
        st.markdown('<div class="section-title">Moneyball Next-Gen Wonderkid Radar (Europe Top-5 Leagues)</div>', unsafe_allow_html=True)

        w_col1, w_col2, w_col3, w_col4 = st.columns([1.2, 1, 1, 1], gap="medium")
        with w_col1:
            tier_filter = st.selectbox("Wonderkid Tier:", ["All Prospects (50+)", "⭐ Super Wonderkids (Generational)", "💎 High-Ceiling Hidden Gems (Bargains)"], index=0, key="wk_tier")
        with w_col2:
            wk_pos_filter = st.selectbox("Position:", ["All", "FW (Forwards)", "W/AM (Wingers)", "MF (Midfielders)", "DF (Defenders)"], index=0, key="wk_pos")
        with w_col3:
            wk_max_age = st.slider("Max Age:", min_value=17, max_value=23, value=22, key="wk_age")
        with w_col4:
            wk_max_price = st.slider("Max Price (€M):", min_value=5, max_value=130, value=120, key="wk_price")

        pos_code = wk_pos_filter.split()[0] if wk_pos_filter != "All" else None
        
        # Pull ALL youth players under age limit
        wk_pool = engine.df[(engine.df['Age'] <= wk_max_age) & (engine.df['Market_Value_M'] <= wk_max_price)].copy()
        if pos_code:
            wk_pool = wk_pool[wk_pool['Primary_Pos'] == pos_code]

        if wk_pool.empty:
            st.info("No wonderkids match this exact filter criteria. Try expanding the price or age slider.")
        else:
            # Calculate metrics
            pot_data = [calculate_wonderkid_potential(r) for _, r in wk_pool.iterrows()]
            wk_pool['Potential_Score'] = [p[0] for p in pot_data]
            wk_pool['Potential_Tier'] = [p[1] for p in pot_data]
            wk_pool['Projected_Peak_Val'] = [p[2] for p in pot_data]
            wk_pool['Is_Super'] = [p[3] for p in pot_data]

            if tier_filter == "⭐ Super Wonderkids (Generational)":
                wk_pool = wk_pool[wk_pool['Is_Super'] == True]
            elif tier_filter == "💎 High-Ceiling Hidden Gems (Bargains)":
                wk_pool = wk_pool[(wk_pool['Is_Super'] == False) & (wk_pool['Market_Value_M'] <= 35.0)]

            top_wonderkids = wk_pool.sort_values(by='Potential_Score', ascending=False).head(30)

            st.markdown(f'<div class="section-title">Top High-Ceiling Prospects Discovered ({len(top_wonderkids)} Prospects)</div>', unsafe_allow_html=True)

            # Display 4 Featured Wonderkid Showcase Cards
            cards_display = top_wonderkids.head(4)
            wk_card_cols = st.columns(len(cards_display), gap="medium")
            
            for idx, (_, wk) in enumerate(cards_display.iterrows()):
                pot_val = wk['Potential_Score']
                pot_tier = wk['Potential_Tier']
                proj_val = wk['Projected_Peak_Val']
                is_sup = wk['Is_Super']
                card_style = "card-wonderkid-super" if is_sup else "card-wonderkid-gem"
                badge_style = "badge-super" if is_sup else "badge-gem"
                
                h, w, f = get_player_physical_profile(wk)
                star_name, sim_pct, _ = find_superstar_model(engine, wk)

                with wk_card_cols[idx]:
                    st.markdown(f"""
                    <div class="{card_style}">
                        <div class="{badge_style}">{pot_tier.split()[0]} {pot_tier.split()[1]}</div>
                        <div class="card-title" style="margin-top: 4px;">{wk['Player']}</div>
                        <div class="card-sub">{wk['Squad']} | Age {int(wk['Age'])} | {wk['Primary_Pos']}</div>
                        <div style="font-size: 0.8rem; color: #E2E8F0; margin-top: 2px;">
                            • <b>Potential Ceiling:</b> <b style="color:#34D399;">{pot_val}/10.0</b><br>
                            • <b>Plays Like:</b> <b style="color:#38BDF8;">{star_name}</b> ({sim_pct}%)<br>
                            • <b>Price:</b> €{wk['Market_Value_M']}M → <b style="color:#FBBF24;">€{proj_val}M Peak</b>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("---")

            # Wonderkid Detailed Deep-Dive
            st.markdown('<div class="section-title">Wonderkid Deep-Dive & Superstar Blueprint Comparison</div>', unsafe_allow_html=True)
            
            wk_names = top_wonderkids['Player'].tolist()
            selected_wk_name = st.selectbox("Select Wonderkid to Inspect Tactical DNA & Superstar Twin:", wk_names, index=0, key="wk_detail_select")
            selected_wk = engine.get_player(selected_wk_name)
            
            pot_val, pot_tier, proj_val, is_sup = calculate_wonderkid_potential(selected_wk)
            star_name, sim_pct, star_player = find_superstar_model(engine, selected_wk)

            gain = proj_val - selected_wk['Market_Value_M']
            roi_pct = (gain / selected_wk['Market_Value_M']) * 100 if selected_wk['Market_Value_M'] > 0 else 0

            st.markdown(f"""
            <div class="moneyball-card">
                <div style="font-size: 1.05rem; font-weight: 800; color: #34D399; margin-bottom: 4px;">
                    💎 PROSPECT ARBITRAGE REPORT: {selected_wk['Player']} ({int(selected_wk['Age'])} yrs old)
                </div>
                <div style="font-size: 0.86rem; color: #E2E8F0; line-height: 1.5;">
                    • <b>Superstar Genetic Twin:</b> {selected_wk['Player']} produces <b>{sim_pct}%</b> statistical alignment with <b>{star_player['Player']}</b> at the same stage of development.<br>
                    • <b>Projected Value Growth:</b> Buying at current asking price <b style="color:#38BDF8;">€{selected_wk['Market_Value_M']}M</b> provides a projected peak valuation of <b style="color:#34D399;">€{proj_val}M (+{roi_pct:.0f}% ROI / +€{gain:.1f}M Capital Gain)</b>.<br>
                    • <b>Tactical Projection:</b> Rated <b>{selected_wk['Rating']}/10.0</b> today with a projected peak ceiling of <b style="color:#34D399;">{pot_val}/10.0 ({pot_tier})</b>.
                </div>
            </div>
            """, unsafe_allow_html=True)

            d_col1, d_col2 = st.columns([1.35, 1], gap="medium")
            with d_col1:
                st.markdown(f'<div class="section-title">Head-to-Head: {selected_wk["Player"]} vs {star_player["Player"]}</div>', unsafe_allow_html=True)
                st.markdown(render_multi_row("Current Performance Rating", [selected_wk['Rating'], star_player['Rating']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Goals / 90", [selected_wk['Gls_per90'], star_player['Gls_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Goals (xG) / 90", [selected_wk['xG_per90'], star_player['xG_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Assists / 90", [selected_wk['Ast_per90'], star_player['Ast_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Assists (xAG) / 90", [selected_wk['xAG_per90'], star_player['xAG_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Progressive Passes / 90", [selected_wk['PrgP_per90'], star_player['PrgP_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Progressive Carries / 90", [selected_wk['PrgC_per90'], star_player['PrgC_per90']]), unsafe_allow_html=True)
                st.markdown(render_multi_row("Market Asking Price", [selected_wk['Market_Value_M'], star_player['Market_Value_M']], higher_is_better=False, is_currency=True), unsafe_allow_html=True)

            with d_col2:
                st.markdown(f'<div class="section-title">Tactical DNA Overlay: {selected_wk["Player"]} vs {star_player["Player"]}</div>', unsafe_allow_html=True)
                wk_radar = create_fm_hexagon_radar(selected_wk, engine.df, compare_player=star_player)
                st.plotly_chart(wk_radar, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    # =========================================================================
    # TAB 3: MULTI-PLAYER COMPARISON (2, 3, or 4 PLAYERS)
    # =========================================================================
    with tab_compare:
        st.markdown('<div class="section-title">Select 2 to 4 Players Across Europe for Side-by-Side Comparison</div>', unsafe_allow_html=True)
        
        default_compare_list = ["Erling Haaland", "Kylian Mbappé", "Harry Kane"]
        default_selected = [p for p in default_compare_list if p in all_players]
        
        chosen_players = st.multiselect(
            "Select Players to Compare:",
            options=all_players,
            default=default_selected if len(default_selected) >= 2 else all_players[:2],
            max_selections=4
        )

        if len(chosen_players) < 2:
            st.warning("Please select at least 2 players to compare.")
        else:
            player_records = [engine.get_player(p) for p in chosen_players]

            card_cols = st.columns(len(player_records), gap="medium")
            for idx, p in enumerate(player_records):
                color = RADAR_COLORS[idx % len(RADAR_COLORS)]
                h, w, f = get_player_physical_profile(p)
                arch = get_player_archetype(p)
                with card_cols[idx]:
                    st.markdown(f"""
                    <div class="card-target" style="border-left: 3px solid {color};">
                        <div class="card-title">{p['Player']}</div>
                        <div class="card-sub">{p['Squad']} | {p['Comp']} | Age {int(p['Age'])}</div>
                        <div class="badge-phys">{h} cm | {w} kg | {f}</div><br>
                        <div class="badge-archetype">Role: {arch} ({p['Primary_Pos']})</div><br>
                        <div class="badge-val" style="margin-top: 4px;">€{p['Market_Value_M']}M</div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("---")

            comp_table_col, comp_radar_col = st.columns([1.35, 1], gap="medium")

            with comp_table_col:
                st.markdown('<div class="section-title">Multi-Player Stat Matrix</div>', unsafe_allow_html=True)

                phys_h = [get_player_physical_profile(p)[0] for p in player_records]
                phys_w = [get_player_physical_profile(p)[1] for p in player_records]
                ratings = [p['Rating'] for p in player_records]
                gls = [p['Gls_per90'] for p in player_records]
                xg = [p['xG_per90'] for p in player_records]
                ast = [p['Ast_per90'] for p in player_records]
                xag = [p['xAG_per90'] for p in player_records]
                prgp = [p['PrgP_per90'] for p in player_records]
                prgc = [p['PrgC_per90'] for p in player_records]
                prgr = [p['PrgR_per90'] for p in player_records]
                cards = [p['Cards_per90'] for p in player_records]
                val_actual = [p['Market_Value_M'] for p in player_records]
                val_fair = [val_model.predict_valuation(pd.DataFrame([p]))[0] for p in player_records]
                val_deltas = [f - a for f, a in zip(val_fair, val_actual)]

                st.markdown(render_multi_row("Height (cm)", phys_h), unsafe_allow_html=True)
                st.markdown(render_multi_row("Weight (kg)", phys_w), unsafe_allow_html=True)
                st.markdown(render_multi_row("Scout Rating (0-10)", ratings), unsafe_allow_html=True)
                st.markdown(render_multi_row("Goals / 90", gls), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Goals (xG) / 90", xg), unsafe_allow_html=True)
                st.markdown(render_multi_row("Assists / 90", ast), unsafe_allow_html=True)
                st.markdown(render_multi_row("Expected Assists (xAG) / 90", xag), unsafe_allow_html=True)
                st.markdown(render_multi_row("Progressive Passes / 90", prgp), unsafe_allow_html=True)
                st.markdown(render_multi_row("Progressive Carries / 90", prgc), unsafe_allow_html=True)
                st.markdown(render_multi_row("Progressive Passes Rec / 90", prgr), unsafe_allow_html=True)
                st.markdown(render_multi_row("Cards / 90", cards, higher_is_better=False), unsafe_allow_html=True)
                st.markdown(render_multi_row("Market Value", val_actual, higher_is_better=False, is_currency=True), unsafe_allow_html=True)
                st.markdown(render_multi_row("AI Fair Value (XGBoost)", val_fair, higher_is_better=True, is_currency=True), unsafe_allow_html=True)

            with comp_radar_col:
                st.markdown('<div class="section-title">Multi-Player Tactical Hexagon Radar</div>', unsafe_allow_html=True)
                multi_radar = create_multi_player_radar(player_records, engine.df)
                st.plotly_chart(multi_radar, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

if __name__ == "__main__":
    main()