
import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "outputs" / "normalized_features.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

RESULT_FILE = OUTPUT_DIR / "anomaly_results.csv"
SUMMARY_FILE = OUTPUT_DIR / "anomaly_summary.json"
PLOT_FILE = OUTPUT_DIR / "anomaly_visualization.png"

FEATURES = ["HR", "SpO2", "SBP", "DBP", "Temp", "ECG"]


def main():
    print("===== MODULE 4: AI ANOMALY DETECTION =====")

    if not INPUT_FILE.exists():
        print("ERROR: Module 1 dataset not found.")
        return

    # Load normalized health data
    df = pd.read_csv(INPUT_FILE)

    required = ["time_seconds"] + FEATURES
    missing = set(required) - set(df.columns)

    if missing:
        print("ERROR: Missing columns:", sorted(missing))
        return

    df = df[required].apply(pd.to_numeric, errors="coerce")
    df = df.dropna()

    if df.empty:
        print("ERROR: No valid health data available.")
        return

    # Create one-second windows.
    # This avoids treating repeated samples as separate observations.
    df["window_second"] = df["time_seconds"].astype(int)

    aggregated = df.groupby("window_second")[FEATURES].agg(
        ["mean", "std"]
    )

    # Flatten column names
    aggregated.columns = [
        f"{feature}_{stat}"
        for feature, stat in aggregated.columns
    ]

    aggregated = aggregated.fillna(0)

    if len(aggregated) < 10:
        print("ERROR: Not enough time windows for model training.")
        return

    # Train unsupervised anomaly detection model
    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=42
    )

    predictions = model.fit_predict(aggregated)

    # -1 means potential anomaly; 1 means normal
    results = aggregated.copy()
    results.insert(0, "time_seconds", aggregated.index)
    results["prediction"] = predictions
    results["status"] = results["prediction"].map({
        1: "Normal",
        -1: "Potential Anomaly"
    })

    results["anomaly_score"] = model.decision_function(aggregated)

    # Save results
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(RESULT_FILE, index=False)

    total = len(results)
    normal_count = int((predictions == 1).sum())
    anomaly_count = int((predictions == -1).sum())

    summary = {
        "model": "Isolation Forest",
        "input_file": str(INPUT_FILE),
        "total_windows": total,
        "normal_windows": normal_count,
        "potential_anomaly_windows": anomaly_count,
        "anomaly_percentage": round(
            anomaly_count / total * 100, 2
        ),
        "contamination_setting": 0.05,
        "note": (
            "Unsupervised screening result, not a medical diagnosis. "
            "Anomaly labels are model-generated and require validation."
        )
    }

    with SUMMARY_FILE.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    # Create anomaly visualization
    plt.figure(figsize=(12, 5))

    normal = results[results["prediction"] == 1]
    anomalies = results[results["prediction"] == -1]

    plt.scatter(
        normal["time_seconds"],
        normal["ECG_mean"],
        label="Normal",
        s=20
    )

    plt.scatter(
        anomalies["time_seconds"],
        anomalies["ECG_mean"],
        label="Potential Anomaly",
        marker="x",
        s=45
    )

    plt.xlabel("Time (seconds)")
    plt.ylabel("Normalized ECG Mean")
    plt.title("AI-Based Health Data Anomaly Detection")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOT_FILE, dpi=150)
    plt.close()

    print("\nAI model training completed.")
    print("Model: Isolation Forest")
    print("Total windows:", total)
    print("Normal windows:", normal_count)
    print("Potential anomalies:", anomaly_count)
    print("\nOutput files:")
    print(RESULT_FILE)
    print(SUMMARY_FILE)
    print(PLOT_FILE)


if __name__ == "__main__":
    main()
