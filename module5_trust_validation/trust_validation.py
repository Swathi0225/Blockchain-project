
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

BLOCKCHAIN_FILE = OUTPUT_DIR / "blockchain_ledger.json"
ANOMALY_FILE = OUTPUT_DIR / "anomaly_results.csv"

def verify_blockchain():
    try:
        from module3_blockchain.blockchain import Blockchain

        blockchain = Blockchain()
        blockchain.load_chain()

        if blockchain.verify_chain():
            return True, "Blockchain integrity verified."

        return False, "Blockchain integrity verification failed."

    except Exception as error:
        return False, f"Blockchain verification error: {error}"


def verify_ai_results():
    try:
        import pandas as pd

        if not ANOMALY_FILE.exists():
            return False, "AI anomaly results file not found.", []

        df = pd.read_csv(ANOMALY_FILE)

        required_columns = {"prediction", "status", "time_seconds"}

        if not required_columns.issubset(df.columns):
            return False, "Required AI result columns are missing.", []

        if df.empty:
            return False, "AI results file is empty.", []

        anomalies = df[df["prediction"] == -1]

        alerts = []

        for _, row in anomalies.iterrows():
            alerts.append({
                "time_seconds": float(row["time_seconds"]),
                "status": str(row["status"]),
                "message": "Potential anomaly detected. Review required."
            })

        return True, "AI results verified.", alerts

    except Exception as error:
        return False, f"AI verification error: {error}", []


def main():
    print("\n===== MODULE 5: TRUST VALIDATION =====")

    blockchain_valid, blockchain_message = verify_blockchain()

    ai_valid, ai_message, alerts = verify_ai_results()

    overall_trust = blockchain_valid and ai_valid

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "blockchain_integrity": {
            "valid": blockchain_valid,
            "message": blockchain_message
        },
        "ai_result_validation": {
            "valid": ai_valid,
            "message": ai_message
        },
        "overall_trust_status": "TRUSTED" if overall_trust else "NOT VERIFIED",
        "total_alerts": len(alerts),
        "alerts": alerts,
        "note": "AI alerts are screening results, not medical diagnoses."
    }

    OUTPUT_DIR.mkdir(exist_ok=True)

    report_file = OUTPUT_DIR / "trust_validation_report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nBlockchain:", blockchain_message)
    print("AI Results:", ai_message)
    print("Overall Trust:", report["overall_trust_status"])
    print("Potential Alerts:", len(alerts))

    if alerts:
        print("\nPotential Anomaly Alerts:")
        for alert in alerts:
            print(
                f"Time: {alert['time_seconds']} seconds | "
                f"{alert['message']}"
            )

    print("\nTrust report saved:", report_file)


if __name__ == "__main__":
    main()
