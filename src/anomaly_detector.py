"""Statistical anomaly detector using rolling 14-day city-level Z-scores."""

from __future__ import annotations

import pandas as pd
from pydantic import BaseModel

MONITORED_METRICS: dict[str, str] = {
    "sla_breach_pct": "higher_is_bad",
    "cancel_pct": "higher_is_bad",
    "avg_fulfillment_min": "higher_is_bad",
    "checkout_conv_pct": "lower_is_bad",
    "orders": "lower_is_bad",
}


class AnomalyAlert(BaseModel):
    date: str
    city: str
    metric: str
    current_value: float
    baseline_mean: float
    z_score: float
    severity: str  # "CRITICAL" | "WARNING"
    direction: str  # "spike" | "drop"
    top_affected_clusters: list[str]


def detect_city_anomalies(
    df: pd.DataFrame,
    window: int = 14,
    warn_z: float = 2.5,
    crit_z: float = 4.0,
) -> list[AnomalyAlert]:
    """Aggregate daily city metrics and flag statistically abnormal spikes/drops."""
    agg = (
        df.groupby(["date", "city"], as_index=False)
        .agg(
            orders=("orders", "sum"),
            checkout_conv_pct=("checkout_conv_pct", "mean"),
            sla_breach_pct=("sla_breach_pct", "mean"),
            cancel_pct=("cancel_pct", "mean"),
            avg_fulfillment_min=("avg_fulfillment_min", "mean"),
        )
        .sort_values(["city", "date"])
    )

    alerts: list[AnomalyAlert] = []
    for city, g in agg.groupby("city"):
        g = g.reset_index(drop=True)
        for metric, bad_dir in MONITORED_METRICS.items():
            # Shifted rolling baseline avoids contaminating baseline with the anomaly day itself
            roll_mean = g[metric].shift(1).rolling(window=window, min_periods=7).mean()
            roll_std = g[metric].shift(1).rolling(window=window, min_periods=7).std().replace(0, 1e-6)
            z_series = (g[metric] - roll_mean) / roll_std

            for idx in range(len(g)):
                z = z_series.iloc[idx]
                if pd.isna(z):
                    continue
                is_bad = (bad_dir == "higher_is_bad" and z >= warn_z) or (bad_dir == "lower_is_bad" and z <= -warn_z)
                if not is_bad:
                    continue
                dt = str(g.loc[idx, "date"])
                day_slice = df[(df["date"] == dt) & (df["city"] == city)]
                ascending = bad_dir == "lower_is_bad"
                worst_clusters = (
                    day_slice.sort_values(metric, ascending=ascending)["cluster_id"].head(3).tolist()
                )
                severity = "CRITICAL" if abs(z) >= crit_z else "WARNING"
                alerts.append(
                    AnomalyAlert(
                        date=dt,
                        city=str(city),
                        metric=metric,
                        current_value=round(float(g.loc[idx, metric]), 2),
                        baseline_mean=round(float(roll_mean.iloc[idx]), 2),
                        z_score=round(float(z), 2),
                        severity=severity,
                        direction="spike" if z > 0 else "drop",
                        top_affected_clusters=worst_clusters,
                    )
                )

    alerts.sort(key=lambda a: (a.date, abs(a.z_score)), reverse=True)
    return alerts
