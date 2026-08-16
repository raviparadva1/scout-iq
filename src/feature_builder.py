import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

PROCESSED_PATH = os.path.join("data", "processed", "players_cleaned.csv")

TACTICAL_METRICS = [
    'Gls_per90', 'Ast_per90', 'G+A_per90',
    'xG_per90', 'xAG_per90', 'npxG_per90', 'npxG+xAG_per90',
    'PrgC_per90', 'PrgP_per90', 'PrgR_per90', 'Cards_per90'
]

# Position-specific tactical weighting profiles
POSITION_WEIGHTS = {
    'FW': {
        'Gls_per90': 2.5, 'xG_per90': 2.5, 'npxG_per90': 2.5,
        'G+A_per90': 2.0, 'PrgR_per90': 1.8, 'xAG_per90': 1.2,
        'Ast_per90': 1.0, 'PrgC_per90': 1.0, 'PrgP_per90': 0.8,
        'npxG+xAG_per90': 2.0, 'Cards_per90': 0.3
    },
    'W/AM': {
        'PrgC_per90': 2.2, 'xAG_per90': 2.2, 'Ast_per90': 2.0,
        'xG_per90': 1.8, 'Gls_per90': 1.8, 'PrgR_per90': 1.8,
        'PrgP_per90': 1.5, 'npxG+xAG_per90': 2.0, 'G+A_per90': 2.0,
        'npxG_per90': 1.5, 'Cards_per90': 0.3
    },
    'MF': {
        'PrgP_per90': 2.5, 'xAG_per90': 2.2, 'Ast_per90': 2.0,
        'PrgC_per90': 1.8, 'npxG+xAG_per90': 1.5, 'PrgR_per90': 1.2,
        'xG_per90': 1.0, 'Gls_per90': 1.0, 'G+A_per90': 1.2,
        'npxG_per90': 0.8, 'Cards_per90': 0.5
    },
    'DF': {
        'PrgP_per90': 2.5, 'PrgC_per90': 1.8, 'Cards_per90': 0.8,
        'PrgR_per90': 1.0, 'xAG_per90': 1.0, 'Ast_per90': 0.8,
        'Gls_per90': 0.5, 'xG_per90': 0.5, 'npxG_per90': 0.5,
        'G+A_per90': 0.5, 'npxG+xAG_per90': 0.8
    }
}

def load_and_scale_features():
    if not os.path.exists(PROCESSED_PATH):
        raise FileNotFoundError(f"{PROCESSED_PATH} not found. Run data_loader.py first.")

    df = pd.read_csv(PROCESSED_PATH)
    available_metrics = [m for m in TACTICAL_METRICS if m in df.columns]

    # Z-Score Standardization
    scaler = StandardScaler()
    scaled_matrix = scaler.fit_transform(df[available_metrics].values)

    # Apply positional weights per row
    weighted_matrix = np.zeros_like(scaled_matrix)
    for idx, row in df.iterrows():
        pos = row['Primary_Pos']
        weights = POSITION_WEIGHTS.get(pos, {m: 1.0 for m in available_metrics})
        w_vector = np.array([weights.get(m, 1.0) for m in available_metrics])
        weighted_matrix[idx] = scaled_matrix[idx] * w_vector

    # 2D PCA Dimensionality Reduction
    pca = PCA(n_components=2, random_state=42)
    pca_coords = pca.fit_transform(weighted_matrix)
    df['PCA1'] = np.round(pca_coords[:, 0], 3)
    df['PCA2'] = np.round(pca_coords[:, 1], 3)

    return df, weighted_matrix, available_metrics

if __name__ == "__main__":
    df, matrix, metrics = load_and_scale_features()
    print(f"Weighted feature matrix generated for {len(df)} players.")