# ⚽ ScoutIQ | Autonomous Football Scouting & Moneyball Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io/)
[![XGBoost](https://img.shields.io/badge/ML-XGBoost%20Regressor-green.svg)](https://xgboost.readthedocs.io/)
[![Plotly](https://img.shields.io/badge/Visualization-Plotly%20Interactive-purple.svg)](https://plotly.com/)

> **ScoutIQ** is an advanced football recruitment and player intelligence platform powered by **Cosine Vector Similarity**, **Supervised Machine Learning (XGBoost)**, and **Positional Tactical Vector Weighting** across Europe's Top 5 Leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1).

---

## 🌟 Key Capabilities

### 1. 🔍 AI Player Similarity & Tactical Twin Finder
- **Role-Weighted Vector Math:** Calculates statistical twins using customized positional weights for Defenders (`DF`), Midfielders (`MF`), Wingers/Attacking Midfielders (`W/AM`), and Forwards (`FW`).
- **Dynamic 6-Pillar Hexagon Radars:** Automatically swaps tactical axes based on player position.
- **Interactive Anti-Collision Scatter Plots:** Customizable X/Y metric axes with hover tooltips and quadrant crosshairs.
- **📥 One-Click Executive Scout Dossiers:** Export downloadable `.md` scouting briefs for club technical directors.

### 2. 💰 Moneyball Intelligence & U-21 Wonderkid Radar
- **XGBoost Valuation Engine:** Trained on performance metrics to calculate intrinsic fair market values and detect undervalued transfer targets.
- **Generational Wonderkid Discovery:** Identifies 50+ European U-21 talents, computes their projected peak potential ceilings (e.g. *9.4/10.0 World-Class*), and identifies the senior superstar blueprint they match.
- **Capital Arbitrage & ROI Projections:** Calculates projected 3-year market value growth.

### 3. 📊 Multi-Player Comparison Arena
- Compare **2 to 4 players simultaneously** in a side-by-side matrix with category winner badges and multi-player radar overlays.

---

## 🛠️ Architecture & Tech Stack

- **Frontend & App Framework:** [Streamlit](https://streamlit.io/) with custom dark UI
- **Machine Learning & Vector Math:** `scikit-learn`, `xgboost`, `scipy`
- **Data Engineering:** `pandas`, `numpy` (FBref Top-5 Leagues seasonal dataset)
- **Interactive Visualizations:** `plotly` (Polar Radars & 2D Scatter)

---

## 🚀 Quickstart & Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/scout-iq.git
cd scout-iq

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the ScoutIQ Platform
streamlit run app.py