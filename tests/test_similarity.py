import pytest
import os
import pandas as pd
from src.data_loader import clean_player_data
from src.feature_builder import load_and_scale_features
from src.similarity import PlayerSimilarityEngine

def test_data_loader_filtering():
    """Verify data loader removes GKs and respects minimum minutes."""
    df = clean_player_data(min_minutes=450)
    assert len(df) > 0
    assert "GK" not in df['Primary_Pos'].values
    assert (df['Min'] >= 450).all()

def test_feature_scaling():
    """Verify feature matrix scaling and PCA output dimensions."""
    df, scaled_matrix, metrics = load_and_scale_features()
    assert scaled_matrix.shape[0] == len(df)
    assert scaled_matrix.shape[1] == len(metrics)
    assert 'PCA1' in df.columns and 'PCA2' in df.columns

def test_similarity_engine_search():
    """Verify similarity search returns expected number of matches with match scores."""
    engine = PlayerSimilarityEngine()
    target, twins = engine.find_similar_players("Bukayo Saka", top_k=5, same_position_only=True)
    
    assert len(twins) == 5
    assert "Bukayo Saka" not in twins['Player'].values  # Target player shouldn't be in twins
    assert (twins['Similarity'] <= 100.0).all()
    assert (twins['Similarity'] >= 0.0).all()

def test_similarity_engine_age_filter():
    """Verify age filter restricts candidate age properly."""
    engine = PlayerSimilarityEngine()
    target, twins = engine.find_similar_players("Declan Rice", top_k=5, max_age=23)
    assert (twins['Age'] <= 23).all()