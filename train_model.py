import os
import json
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from core.feature_extractor import FEATURE_COLUMNS

def main():
    data_path = os.path.join("dataset", "dataset_phishing.csv")
    df = pd.read_csv(data_path)

    X = df[FEATURE_COLUMNS]
    y = df["status"].map({"legitimate": 0, "phishing": 1})

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred) * 100, 2),
        "precision": round(precision_score(y_test, y_pred) * 100, 2),
        "recall": round(recall_score(y_test, y_pred) * 100, 2),
        "f1_score": round(f1_score(y_test, y_pred) * 100, 2),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "total_data": len(df),
        "train_size": len(X_train),
        "test_size": len(X_test),
    }

    os.makedirs("model", exist_ok=True)
    joblib.dump(model, os.path.join("model", "phishing_model.pkl"))
    with open(os.path.join("model", "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=4)

    print("Training selesai! Model tersimpan di folder model/")
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()