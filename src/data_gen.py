"""Synthetic 45-day hyperlocal delivery KPI generator across 50 clusters with injected incidents."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd


def generate_kpi_data(days: int = 45, num_clusters: int = 50, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cities = ["Pune", "Bengaluru", "Hyderabad", "Lucknow"]
    start = date(2026, 11, 1)

    rows: list[dict] = []
    for d_idx in range(days):
        dt = (start + timedelta(days=d_idx)).isoformat()
        for c_id in range(1, num_clusters + 1):
            city = cities[(c_id - 1) % len(cities)]
            cluster = f"Cluster-{c_id:02d}"

            orders = int(max(40, rng.normal(125, 12)))
            aov = float(max(180, rng.normal(340, 18)))
            conv_pct = float(np.clip(rng.normal(29.0, 1.4), 10, 50))
            sla_breach_pct = float(np.clip(rng.normal(6.5, 1.1), 0.5, 45))
            cancel_pct = float(np.clip(rng.normal(4.2, 0.8), 0.5, 35))
            fulfillment_min = float(max(18, rng.normal(33.5, 2.2)))
            active_riders = int(max(10, rng.normal(24, 3)))

            # Inject 3 realistic incidents near the end of the window
            if d_idx == days - 3 and city == "Pune":
                # Incident 1: Heavy rain rider shortage in Pune
                sla_breach_pct += float(rng.uniform(11.0, 16.0))
                fulfillment_min += float(rng.uniform(9.0, 13.5))
                active_riders = max(6, active_riders - 9)
                cancel_pct += float(rng.uniform(4.0, 6.5))
            elif d_idx == days - 2 and city == "Hyderabad" and c_id % 8 == 3:
                # Incident 2: Kitchen prep bottleneck in subset of Hyderabad clusters
                fulfillment_min += float(rng.uniform(10.0, 14.0))
                sla_breach_pct += float(rng.uniform(9.0, 13.0))
            elif d_idx == days - 1 and city == "Bengaluru":
                # Incident 3: Checkout fee/promo experiment drops conversion in Bengaluru
                conv_pct -= float(rng.uniform(7.5, 10.5))
                orders = max(25, int(orders * 0.78))

            rows.append(
                {
                    "date": dt,
                    "city": city,
                    "cluster_id": cluster,
                    "orders": orders,
                    "aov_inr": round(aov, 2),
                    "checkout_conv_pct": round(conv_pct, 2),
                    "sla_breach_pct": round(sla_breach_pct, 2),
                    "cancel_pct": round(cancel_pct, 2),
                    "avg_fulfillment_min": round(fulfillment_min, 2),
                    "active_riders": active_riders,
                }
            )
    return pd.DataFrame(rows)
