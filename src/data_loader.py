import os
import pandas as pd
import numpy as np

RAW_PATH = os.path.join("data", "raw", "top5_leagues_player_stats.csv")
PROCESSED_PATH = os.path.join("data", "processed", "players_cleaned.csv")

def standardize_nation(nat_str):
    if pd.isna(nat_str):
        return "Unknown"
    parts = str(nat_str).strip().split()
    return parts[-1].upper() if len(parts) > 1 else parts[0].upper()

def map_position(pos_str):
    if pd.isna(pos_str):
        return "Unknown"
    pos = str(pos_str).strip().upper()
    if "GK" in pos:
        return "GK"
    elif "FW" in pos and "MF" in pos:
        return "W/AM"
    elif "FW" in pos:
        return "FW"
    elif "MF" in pos and "DF" in pos:
        return "MF"
    elif "MF" in pos:
        return "MF"
    elif "DF" in pos:
        return "DF"
    return "MF"

def estimate_market_value(row):
    """
    Estimates market value in € Millions based on performance output, 
    age curve, and league tier.
    """
    age = row['Age']
    gls = row['Gls_per90']
    ast = row['Ast_per90']
    xg = row['xG_per90']
    xag = row['xAG_per90']
    prgp = row['PrgP_per90']
    prgc = row['PrgC_per90']
    comp = str(row['Comp'])

    # Base value from tactical output
    output_score = (gls * 25) + (ast * 20) + (xg * 15) + (xag * 15) + (prgp * 1.5) + (prgc * 1.5)
    
    # Age multiplier (peak value 21 - 25)
    if age <= 21:
        age_mult = 1.45
    elif age <= 25:
        age_mult = 1.30
    elif age <= 28:
        age_mult = 1.05
    elif age <= 31:
        age_mult = 0.75
    else:
        age_mult = 0.40

    # League multiplier
    league_mult = 1.25 if "Premier League" in comp else (1.1 if "La Liga" in comp else 1.0)
    
    val = (output_score * age_mult * league_mult) + 3.0
    return float(np.round(np.clip(val, 2.0, 180.0), 1))

def calculate_scout_rating(df):
    """
    Calculates a dynamic 0.00 - 10.00 match performance rating like SofaScore.
    """
    z_gls = (df['Gls_per90'] - df['Gls_per90'].mean()) / (df['Gls_per90'].std() + 1e-5)
    z_ast = (df['Ast_per90'] - df['Ast_per90'].mean()) / (df['Ast_per90'].std() + 1e-5)
    z_xg = (df['xG_per90'] - df['xG_per90'].mean()) / (df['xG_per90'].std() + 1e-5)
    z_xag = (df['xAG_per90'] - df['xAG_per90'].mean()) / (df['xAG_per90'].std() + 1e-5)
    z_prgp = (df['PrgP_per90'] - df['PrgP_per90'].mean()) / (df['PrgP_per90'].std() + 1e-5)
    z_prgc = (df['PrgC_per90'] - df['PrgC_per90'].mean()) / (df['PrgC_per90'].std() + 1e-5)

    composite = (z_gls * 0.25) + (z_ast * 0.20) + (z_xg * 0.20) + (z_xag * 0.15) + (z_prgp * 0.10) + (z_prgc * 0.10)
    
    # Scale between 6.00 and 8.80 (standard sofa score spread)
    rating = 6.80 + (composite * 0.45)
    return np.round(np.clip(rating, 6.00, 8.95), 2)

def clean_player_data(min_minutes=450):
    if not os.path.exists(RAW_PATH):
        raise FileNotFoundError(f"Raw data file not found at {RAW_PATH}")

    df = pd.read_csv(RAW_PATH)
    player_col = 'Player' if 'Player' in df.columns else df.columns[1]
    df = df[df[player_col] != 'Player'].copy()

    col_mapping = {
        'Position': 'Pos',
        'Competition': 'Comp',
        'Year_Born': 'Born',
        'Playing Time_MP': 'MP',
        'Playing Time_Starts': 'Starts',
        'Playing Time_Min': 'Min',
        'Playing Time_90s': '90s',
        'Performance_Gls': 'Gls_Total',
        'Performance_Ast': 'Ast_Total',
        'Performance_G+A': 'G+A_Total',
        'Performance_CrdY': 'CrdY',
        'Performance_CrdR': 'CrdR',
        'Expected_xG': 'xG_Total',
        'Expected_xAG': 'xAG_Total',
        'Expected_npxG': 'npxG_Total',
        'Progression_PrgC': 'PrgC_Total',
        'Progression_PrgP': 'PrgP_Total',
        'Progression_PrgR': 'PrgR_Total',
        'Per 90 Minutes_Gls': 'Gls_per90',
        'Per 90 Minutes_Ast': 'Ast_per90',
        'Per 90 Minutes_G+A': 'G+A_per90',
        'Per 90 Minutes_xG': 'xG_per90',
        'Per 90 Minutes_xAG': 'xAG_per90',
        'Per 90 Minutes_npxG': 'npxG_per90',
        'Per 90 Minutes_npxG+xAG': 'npxG+xAG_per90',
    }
    df.rename(columns=col_mapping, inplace=True)

    numeric_cols = [
        'Age', 'Min', '90s', 'Gls_per90', 'Ast_per90', 'G+A_per90',
        'xG_per90', 'xAG_per90', 'npxG_per90', 'npxG+xAG_per90',
        'PrgC_Total', 'PrgP_Total', 'PrgR_Total', 'CrdY', 'CrdR'
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    df['90s'] = df['90s'].replace(0, np.nan)
    df['PrgC_per90'] = (df['PrgC_Total'] / df['90s']).round(2).fillna(0)
    df['PrgP_per90'] = (df['PrgP_Total'] / df['90s']).round(2).fillna(0)
    df['PrgR_per90'] = (df['PrgR_Total'] / df['90s']).round(2).fillna(0)
    df['Cards_per90'] = ((df['CrdY'] + df['CrdR']) / df['90s']).round(2).fillna(0)

    df['Nation'] = df['Nation'].apply(standardize_nation)
    df['Primary_Pos'] = df['Pos'].apply(map_position)
    df['Player'] = df['Player'].astype(str).str.strip()
    df['Squad'] = df['Squad'].astype(str).str.strip()
    df['Comp'] = df['Comp'].astype(str).str.strip()

    df = df[df['Primary_Pos'] != 'GK']
    df = df[df['Min'] >= min_minutes].copy()

    df = df.sort_values(by='Min', ascending=False).drop_duplicates(subset=['Player'], keep='first')

    # Add Estimated Market Values & Ratings
    df['Market_Value_M'] = df.apply(estimate_market_value, axis=1)
    df['Rating'] = calculate_scout_rating(df)

    df = df.sort_values(by='Player').reset_index(drop=True)

    os.makedirs(os.path.dirname(PROCESSED_PATH), exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)
    print(f"✅ Cleaned dataset saved with {len(df)} players to {PROCESSED_PATH}")
    return df

if __name__ == "__main__":
    clean_player_data(min_minutes=450)