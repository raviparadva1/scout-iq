import os
import sys
import numpy as np
import pandas as pd
from scipy import stats
import plotly.graph_objects as go

ALL_METRICS_MAP = {
    "Defensive Discipline (0-10)": "Def_Discipline",
    "Defensive Build-Up (Prog Passes / 90)": "PrgP_per90",
    "Defensive Drive (Prog Carries / 90)": "PrgC_per90",
    "Box Defending & Aerial Presence / 90": "PrgR_per90",
    "Disciplinary Cards / 90": "Cards_per90",
    "Goals / 90": "Gls_per90",
    "Expected Goals (xG) / 90": "xG_per90",
    "Non-Penalty xG / 90": "npxG_per90",
    "Assists / 90": "Ast_per90",
    "Expected Assists (xAG) / 90": "xAG_per90",
    "Goal Contributions (G+A) / 90": "G+A_per90"
}

POSITION_HEXAGON_PILLARS = {
    "DF": [
        ("Defensive Build-Up", "PrgP_per90", True),
        ("Defensive Drive", "PrgC_per90", True),
        ("Box Presence", "PrgR_per90", True),
        ("Creation (xAG)", "xAG_per90", True),
        ("Set-Piece Threat", "xG_per90", True),
        ("Disciplinary Control", "Cards_per90", False)
    ],
    "MF": [
        ("Pass Progression", "PrgP_per90", True),
        ("Playmaking (Ast)", "Ast_per90", True),
        ("Creation (xAG)", "xAG_per90", True),
        ("Ball Carrying", "PrgC_per90", True),
        ("Goal Threat (xG)", "xG_per90", True),
        ("Box Presence", "PrgR_per90", True)
    ],
    "W/AM": [
        ("Creation (xAG)", "xAG_per90", True),
        ("Playmaking (Ast)", "Ast_per90", True),
        ("Ball Carrying", "PrgC_per90", True),
        ("Pass Progression", "PrgP_per90", True),
        ("Goal Threat (xG)", "xG_per90", True),
        ("Finishing Output", "Gls_per90", True)
    ],
    "FW": [
        ("Finishing (Gls)", "Gls_per90", True),
        ("Goal Threat (xG)", "xG_per90", True),
        ("Non-Penalty xG", "npxG_per90", True),
        ("Box Receiving", "PrgR_per90", True),
        ("Creation (xAG)", "xAG_per90", True),
        ("Ball Carrying", "PrgC_per90", True)
    ]
}

RADAR_COLORS = ['#38BDF8', '#F59E0B', '#10B981', '#EC4899', '#A855F7']

def get_player_archetype(player):
    pos = player.get('Primary_Pos', 'FW')
    prgp = player.get('PrgP_per90', 0.0)
    prgc = player.get('PrgC_per90', 0.0)
    xg = player.get('xG_per90', 0.0)
    xag = player.get('xAG_per90', 0.0)

    if pos == 'DF':
        if prgp > 4.5 and prgc > 2.0:
            return "Modern Ball-Playing Defender"
        elif prgc > 2.5:
            return "Overlapping Wing-Back"
        return "Defensive Anchor / Stopper"
    elif pos == 'MF':
        if prgp > 5.5:
            return "Deep-Lying Playmaker"
        elif prgc > 2.2 and prgp > 3.5:
            return "Box-to-Box Engine"
        return "Central Midfield General"
    elif pos == 'W/AM':
        if xg > 0.35 and prgc > 3.0:
            return "Direct Goalscoring Winger"
        elif xag > 0.25:
            return "Creative Playmaker / Winger"
        return "Dynamic Wide Threat"
    else:  # FW
        if xg > 0.55:
            return "Elite Poacher / Box Finisher"
        elif xag > 0.20 and prgp > 2.5:
            return "Complete Target / Link-Up Forward"
        return "Mobile Pressing Forward"

def calculate_pillar_percentiles(player, pool_df, pillars_list):
    scores = []
    for label, col, higher_is_better in pillars_list:
        val = player.get(col, 0.0)
        pct = stats.percentileofscore(pool_df[col], val)
        if not higher_is_better:
            pct = 100.0 - pct
        scores.append(int(np.round(pct)))
    return scores

def create_fm_hexagon_radar(target_player, pool_df, compare_player=None):
    pos = target_player.get('Primary_Pos', 'FW')
    pillars = POSITION_HEXAGON_PILLARS.get(pos, POSITION_HEXAGON_PILLARS['FW'])

    categories = [p[0] for p in pillars]
    target_scores = calculate_pillar_percentiles(target_player, pool_df, pillars)
    
    categories_closed = categories + [categories[0]]
    target_scores_closed = target_scores + [target_scores[0]]

    fig = go.Figure()

    # Target (Blue)
    fig.add_trace(go.Scatterpolar(
        r=target_scores_closed,
        theta=categories_closed,
        fill='toself',
        fillcolor='rgba(56, 189, 248, 0.25)',
        line=dict(color='#38BDF8', width=2.5),
        name=target_player['Player'],
        hoverinfo='theta+r'
    ))

    # Candidate (Orange)
    if compare_player is not None:
        c_name = compare_player['Player'] if 'Player' in compare_player else str(compare_player)
        full_matches = pool_df[pool_df['Player'] == c_name]
        c_record = full_matches.iloc[0] if not full_matches.empty else compare_player

        comp_scores = calculate_pillar_percentiles(c_record, pool_df, pillars)
        comp_scores_closed = comp_scores + [comp_scores[0]]

        fig.add_trace(go.Scatterpolar(
            r=comp_scores_closed,
            theta=categories_closed,
            fill='toself',
            fillcolor='rgba(245, 158, 11, 0.25)',
            line=dict(color='#F59E0B', width=2.5),
            name=c_name,
            hoverinfo='theta+r'
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, linecolor='#334155', gridcolor='#1E293B'),
            angularaxis=dict(linecolor='#334155', gridcolor='#1E293B', tickfont=dict(size=10, color='#CBD5E1')),
            bgcolor='#0F172A'
        ),
        paper_bgcolor='#0F172A',
        plot_bgcolor='#0F172A',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="center", x=0.5, font=dict(color='#F8FAFC', size=11)),
        height=350,
        margin=dict(l=25, r=25, t=25, b=25),
        dragmode=False
    )
    return fig

def create_multi_player_radar(player_list, pool_df):
    """Generates a radar overlay for 2 to 4 players simultaneously."""
    ref_pos = player_list[0].get('Primary_Pos', 'FW')
    pillars = POSITION_HEXAGON_PILLARS.get(ref_pos, POSITION_HEXAGON_PILLARS['FW'])

    categories = [p[0] for p in pillars]
    categories_closed = categories + [categories[0]]

    fig = go.Figure()

    for idx, player in enumerate(player_list):
        color = RADAR_COLORS[idx % len(RADAR_COLORS)]
        scores = calculate_pillar_percentiles(player, pool_df, pillars)
        scores_closed = scores + [scores[0]]

        fig.add_trace(go.Scatterpolar(
            r=scores_closed,
            theta=categories_closed,
            fill='toself',
            fillcolor=f'rgba{tuple(list(int(color.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) + [0.2])}',
            line=dict(color=color, width=2.5),
            name=player['Player'],
            hoverinfo='theta+r'
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, linecolor='#334155', gridcolor='#1E293B'),
            angularaxis=dict(linecolor='#334155', gridcolor='#1E293B', tickfont=dict(size=10, color='#CBD5E1')),
            bgcolor='#0F172A'
        ),
        paper_bgcolor='#0F172A',
        plot_bgcolor='#0F172A',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="center", x=0.5, font=dict(color='#F8FAFC', size=11)),
        height=380,
        margin=dict(l=25, r=25, t=25, b=25),
        dragmode=False
    )
    return fig

def create_custom_scatter(df, target_player, top_twins_df, x_col, y_col, x_label, y_label):
    pos_df = df[df['Primary_Pos'] == target_player['Primary_Pos']].copy()

    if 'Def_Discipline' not in pos_df.columns:
        pos_df['Def_Discipline'] = np.clip(10.0 - (pos_df['Cards_per90'] * 15.0), 1.0, 9.9).round(2)
    if 'Def_Discipline' not in target_player:
        target_player['Def_Discipline'] = np.clip(10.0 - (target_player.get('Cards_per90', 0.0) * 15.0), 1.0, 9.9).round(2)
    if 'Def_Discipline' not in top_twins_df.columns:
        top_twins_df['Def_Discipline'] = np.clip(10.0 - (top_twins_df['Cards_per90'] * 15.0), 1.0, 9.9).round(2)

    x_med = pos_df[x_col].median()
    y_med = pos_df[y_col].median()

    x_max = np.percentile(pos_df[x_col], 98) * 1.15
    y_max = np.percentile(pos_df[y_col], 98) * 1.15

    fig = go.Figure()

    # Background
    fig.add_trace(go.Scatter(
        x=pos_df[x_col],
        y=pos_df[y_col],
        mode='markers',
        marker=dict(size=4.5, color='#475569', opacity=0.28),
        text=[f"<b>{r['Player']}</b> ({r['Squad']})<br>{x_label}: {r[x_col]:.2f}<br>{y_label}: {r[y_col]:.2f}" for _, r in pos_df.iterrows()],
        name=f'{target_player["Primary_Pos"]} Population',
        hoverinfo='text'
    ))

    # Matches
    fig.add_trace(go.Scatter(
        x=top_twins_df[x_col],
        y=top_twins_df[y_col],
        mode='markers',
        marker=dict(
            size=14,
            color='#38BDF8',
            symbol='circle',
            line=dict(width=2, color='#FFFFFF'),
            opacity=0.95
        ),
        name='Top 5 Matches',
        hovertext=[f"<b>{r['Player']}</b><br>{r['Squad']} | {r['Comp']}<br><b>Match: {r['Similarity']}%</b><br>{x_label}: {r[x_col]:.2f}<br>{y_label}: {r[y_col]:.2f}" for _, r in top_twins_df.iterrows()],
        hoverinfo='text'
    ))

    # Target
    fig.add_trace(go.Scatter(
        x=[target_player[x_col]],
        y=[target_player[y_col]],
        mode='markers+text',
        marker=dict(
            size=18,
            color='#F59E0B',
            symbol='diamond',
            line=dict(width=2.5, color='#000000')
        ),
        text=[f"★ {target_player['Player'].split()[-1]}"],
        textposition='top center',
        textfont=dict(color='#F59E0B', size=11, family='Arial Black'),
        name=f"Target ({target_player['Player'].split()[-1]})",
        hoverinfo='text',
        hovertext=f"<b>TARGET: {target_player['Player']}</b><br>{target_player['Squad']} | {target_player['Comp']}<br>{x_label}: {target_player[x_col]:.2f}<br>{y_label}: {target_player[y_col]:.2f}"
    ))

    fig.add_vline(x=x_med, line_width=1, line_dash="dash", line_color="#334155")
    fig.add_hline(y=y_med, line_width=1, line_dash="dash", line_color="#334155")

    fig.add_annotation(
        text="ELITE ZONE ↗",
        xref="paper", yref="paper",
        x=0.98, y=0.98,
        showarrow=False,
        font=dict(size=9, color="#059669", family='Arial Black')
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        xaxis=dict(
            title=x_label,
            showgrid=True,
            gridcolor='#1E293B',
            zeroline=False,
            range=[0, max(x_max, target_player[x_col] * 1.2)]
        ),
        yaxis=dict(
            title=y_label,
            showgrid=True,
            gridcolor='#1E293B',
            zeroline=False,
            range=[0, max(y_max, target_player[y_col] * 1.2)]
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="center", x=0.5, font=dict(color='#94A3B8', size=10)),
        height=350,
        margin=dict(l=20, r=20, t=30, b=20),
        dragmode=False
    )
    return fig