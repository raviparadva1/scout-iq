import sys
import os

# Automatically add project root to python path so it works from anywhere
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from src.feature_builder import load_and_scale_features

class PlayerSimilarityEngine:
    def __init__(self):
        self.df, self.scaled_matrix, self.metrics = load_and_scale_features()
        # Precompute the full pairwise Cosine Similarity Matrix
        self.similarity_matrix = cosine_similarity(self.scaled_matrix)

    def get_all_players(self):
        """Returns sorted list of all available player names."""
        return sorted(self.df['Player'].tolist())

    def find_similar_players(self, target_player_name, top_k=5, same_position_only=True, max_age=None, league_filter=None):
        """
        Finds the top_k most statistically similar players to target_player_name.
        Supports filtering by position, maximum age, and league.
        """
        # Find target player index
        matches = self.df[self.df['Player'].str.lower() == target_player_name.strip().lower()]
        if matches.empty:
            raise ValueError(f"Player '{target_player_name}' not found in database.")

        target_idx = matches.index[0]
        target_row = self.df.iloc[target_idx]

        # Get similarity vector for target player across all players
        sim_scores = self.similarity_matrix[target_idx].copy()

        # Build results dataframe
        results = self.df.copy()
        results['Similarity'] = np.round(sim_scores * 100, 1)

        # Exclude the player themselves
        results = results[results.index != target_idx]

        # Filter 1: Same Tactical Position (e.g. Compare Midfielder to Midfielders)
        if same_position_only:
            results = results[results['Primary_Pos'] == target_row['Primary_Pos']]

        # Filter 2: Age restriction (e.g., age <= 23 for young prospects)
        if max_age is not None:
            results = results[results['Age'] <= max_age]

        # Filter 3: League Filter (e.g. search outside Premier League)
        if league_filter and league_filter != "All":
            results = results[results['Comp'].str.contains(league_filter, case=False, na=False)]

        # Sort by similarity descending
        top_matches = results.sort_values(by='Similarity', ascending=False).head(top_k)

        display_cols = [
            'Player', 'Squad', 'Comp', 'Primary_Pos', 'Age', 'Min',
            'Similarity', 'Gls_per90', 'Ast_per90', 'xG_per90', 'xAG_per90',
            'PrgC_per90', 'PrgP_per90', 'PCA1', 'PCA2'
        ]
        available_display_cols = [c for c in display_cols if c in top_matches.columns]

        return target_row, top_matches[available_display_cols]

if __name__ == "__main__":
    engine = PlayerSimilarityEngine()
    
    # Test query: Find twins for Declan Rice
    test_player = "Declan Rice"
    print(f"\n🔍 Searching for statistical twins for: {test_player}...")
    target, twins = engine.find_similar_players(test_player, top_k=5, same_position_only=True)

    print(f"\nTarget Player Profile: {target['Player']} ({target['Squad']}, {target['Comp']}, Age {target['Age']})")
    print("\nTop 5 Statistical Twins:")
    print(twins[['Player', 'Squad', 'Comp', 'Age', 'Similarity', 'PrgP_per90', 'xAG_per90']].to_string(index=False))