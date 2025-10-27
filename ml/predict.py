import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import joblib
import os

def train_model(data_path: str, model_path: str):
    """Train a simple linear regression model for capacity prediction"""
    df = pd.read_csv(data_path)
    
    # Prepare features (using cycle number as predictor)
    X = df[['cycle']].values
    y = df['capacity'].values
    
    # Train model
    model = LinearRegression()
    model.fit(X, y)
    
    # Save model
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)
    return model

def predict_next_capacity(model_path: str, current_cycle: int, current_capacity: float):
    """Predict next capacity value"""
    try:
        model = joblib.load(model_path)
        next_cycle = current_cycle + 1
        prediction = model.predict([[next_cycle]])[0]
        return max(0, prediction)  # Ensure non-negative capacity
    except:
        # Fallback: simple linear extrapolation
        return current_capacity - 0.2

def load_or_train_model(data_path: str, model_path: str):
    """Load existing model or train new one"""
    if os.path.exists(model_path):
        return joblib.load(model_path)
    else:
        return train_model(data_path, model_path)