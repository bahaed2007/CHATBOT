import pandas as pd
import joblib

MODEL_PATH = './ml/model.pkl'

def train(csv_path=None):
    # Dummy model, nur für Demo
    print("Training dummy model...")
    model = lambda x: x["capacity"] - 0.2  # immer 0.2 weniger als letzte Kapazität
    joblib.dump(model, MODEL_PATH)
    print(f"Dummy model saved at {MODEL_PATH}")

if __name__ == "__main__":
    train()
