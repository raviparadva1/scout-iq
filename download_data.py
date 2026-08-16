import os
import urllib.request
import pandas as pd

RAW_DATA_PATH = os.path.join("data", "raw", "top5_leagues_player_stats.csv")

# Curated open-access FBref European Top 5 Leagues dataset with Per-90 tactical stats
DATA_URL = "https://raw.githubusercontent.com/granth3/football-analytics-datasets/main/top5_leagues_players_per90.csv"

def download_dataset():
    os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
    print("⏳ Downloading European Top 5 Leagues player stats...")
    try:
        urllib.request.urlretrieve(DATA_URL, RAW_DATA_PATH)
        df = pd.read_csv(RAW_DATA_PATH)
        print(f"✅ Successfully downloaded dataset to {RAW_DATA_PATH}!")
        print(f"📊 Dataset Shape: {df.shape[0]} players, {df.shape[1]} columns")
    except Exception as e:
        print(f"❌ Error downloading data: {e}")

if __name__ == "__main__":
    download_dataset()