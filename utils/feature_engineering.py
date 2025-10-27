import pandas as pd

def prepare_for_ml(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['cap_diff_1'] = df['capacity'].diff().fillna(0)
    df['cap_roll_mean_5'] = df['capacity'].rolling(5, min_periods=1).mean()
    return df
