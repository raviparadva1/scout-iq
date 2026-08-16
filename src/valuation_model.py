import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from xgboost import XGBRegressor

class TransferValuationModel:
    def __init__(self, data_path=None):
        if data_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_path = os.path.join(base_dir, 'data', 'processed', 'players_cleaned.csv')
            
        self.df = pd.read_csv(data_path)
        self.features = [
            'Age', 'Rating', 'Gls_per90', 'xG_per90', 'npxG_per90',
            'Ast_per90', 'xAG_per90', 'PrgP_per90', 'PrgC_per90', 'PrgR_per90'
        ]
        self.target_col = 'Market_Value_M'
        self.model = XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.08, random_state=42)
        self._train_model()

    def _train_model(self):
        # 80/20 Train-Test split
        X = self.df[self.features]
        y = self.df[self.target_col]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
        
        self.model.fit(X_train, y_train)
        preds = self.model.predict(X_test)
        self.r2 = r2_score(y_test, preds)
        self.mae = mean_absolute_error(y_test, preds)

    def predict_valuation(self, player_record_or_df):
        """
        Takes a dict, pd.Series, or DataFrame and predicts fair market valuation in millions of Euros.
        """
        if isinstance(player_record_or_df, pd.Series) or isinstance(player_record_or_df, dict):
            row = pd.DataFrame([player_record_or_df])
        else:
            row = player_record_or_df
            
        X = row[self.features].fillna(0)
        preds = self.model.predict(X)
        return np.maximum(preds, 1.0)

if __name__ == "__main__":
    vm = TransferValuationModel()
    print(f"XGBoost Model Trained | Out-of-sample R2 Score: {vm.r2:.3f} | MAE: €{vm.mae:.2f}M")