# AI KPI Monitoring & Anomaly Detection Copilot

> **Original Portfolio Project (Synthetic Hyperlocal Telemetry):** A full-fledged operational monitoring copilot combining **pandas/NumPy statistical anomaly detection** (rolling Z-score + IQR guards), automated **cluster-level root-cause slicing**, structured **Pydantic executive incident briefs**, and an interactive **Streamlit dashboard + Q&A copilot** across 50 synthetic hyperlocal delivery clusters.

## Architecture

```mermaid
flowchart LR
    GEN[Synthetic Telemetry<br/>50 Clusters × 45 Days] --> DET[Anomaly Detector<br/>Rolling Z-Score + Thresholds]
    DET --> RC[Root-Cause Slicer<br/>City / Cluster / Driver]
    RC --> BR[Structured Incident Brief<br/>Pydantic JSON + Actions]
    BR --> UI[Streamlit KPI Dashboard<br/>+ Natural-Language Copilot]
```

## Features

- **Realistic Hyperlocal Data Generator (`src/data_gen.py`):** Simulates 45 days of daily orders, AOV, checkout conversion, cancellation %, SLA breach %, average fulfillment time, and active rider counts across **50 clusters** — with 3 injected operational incidents (rain surge, vendor prep bottleneck, checkout fee drop).
- **Statistical Anomaly Engine (`src/anomaly_detector.py`):** Rolling 14-day Z-score detection (`|z| >= 2.5`) with severity classification (`CRITICAL` / `WARNING`) and directional business impact tagging.
- **Root-Cause & Action Brief Generator (`src/copilot.py`):** Produces structured JSON incident briefs (`summary`, `likely_drivers`, `recommended_actions`, `affected_clusters`) plus a conversational Q&A router answering stakeholder questions (*"Which city had the worst SLA spike?"*, *"Show critical anomalies"*, *"Summarize today's incident brief"*).
- **Interactive Streamlit App (`app.py`):** Executive KPI cards, multi-metric trend charts, anomaly alert table, incident brief inspector, and interactive Q&A copilot chat.

## Quickstart (Zero API Keys Required)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run CLI detection + structured incident brief
python demo.py

# Launch Streamlit dashboard + copilot
streamlit run app.py

# Run test suite
pytest -v
```

## Author

**Ashutosh Vikram Singh** — Generative AI Engineer  
[LinkedIn](https://www.linkedin.com/in/ashuviksin/) · [GitHub](https://github.com/ashuviksin) · ashuviksin@gmail.com
