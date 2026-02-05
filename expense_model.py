import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_anomalies(df):
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    df['anomaly'] = model.fit_predict(df[['Amount']])
    df['fraud'] = df['anomaly'].apply(lambda x: "Yes" if x == -1 else "No")

    return df