"""CLI runner printing detected anomalies and structured Pydantic incident brief."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.anomaly_detector import detect_city_anomalies
from src.copilot import answer_copilot_question, build_incident_brief
from src.data_gen import generate_kpi_data


def main() -> None:
    df = generate_kpi_data()
    alerts = detect_city_anomalies(df)
    brief = build_incident_brief(alerts)

    print("=== STRUCTURED INCIDENT BRIEF (JSON) ===")
    print(json.dumps(brief.model_dump(), indent=2))
    print("\n=== COPILOT Q&A SAMPLE ===")
    for q in ["Which city had the worst SLA anomaly?", "What happened to checkout conversion?"]:
        print(f"\nQ: {q}\nA: {answer_copilot_question(q, df, alerts)}")


if __name__ == "__main__":
    main()
