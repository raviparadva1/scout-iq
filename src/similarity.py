import os
import sys
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

try:
    from src.feature_builder import load_and_scale_features
except ModuleNotFoundError:
    from feature_builder import load_and_scale_features

class PlayerSimilarityEngine:
    def __init__(self):
        self.df, self.scaled_matrix, self.metrics = load_and_scale_features()
        self.similarity_matrix = cosine_similarity(self.scaled_matrix)

    def get_all_players(self):
        return sorted(self.df['Player'].tolist())

    def get_player(self, player_name):
        matches = self.df[self.df['Player'].str.lower() == str(player_name).strip().lower()]
        if matches.empty:
            return None
        return matches.iloc[0]

    def find_similar_players(self, target_player_name, top_k=5, same_position_only=True, max_age=None, max_budget=None, league_filter=None):
        matches = self.df[self.df['Player'].str.lower() == target_player_name.strip().lower()]
        if matches.empty:
            raise ValueError(f"Player '{target_player_name}' not found in database.")

        target_idx = matches.index[0]
        target_row = self.df.iloc[target_idx]

        sim_scores = self.similarity_matrix[target_idx].copy()

        results = self.df.copy()
        results['Similarity'] = np.round(sim_scores * 100, 1)

        # Exclude target player
        results = results[results.index != target_idx]

        if same_position_only:
            results = results[results['Primary_Pos'] == target_row['Primary_Pos']]

        if max_age is not None:
            results = results[results['Age'] <= max_age]

        if max_budget is not None:
            results = results[results['Market_Value_M'] <= max_budget]

        if league_filter and league_filter != "All":
            results = results[results['Comp'].str.contains(league_filter, case=False, na=False)]

        top_matches = results.sort_values(by='Similarity', ascending=False).head(top_k)
        return target_row, top_matches