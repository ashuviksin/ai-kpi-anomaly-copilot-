"""Structured executive incident briefs and conversational KPI Q&A copilot."""

from __future__ import annotations

import pandas as pd
from pydantic import BaseModel

from .anomaly_detector import AnomalyAlert


class IncidentBrief(BaseModel):
    headline: str
    total_alerts: int
    critical_count: int
    affected_cities: list[str]
    likely_drivers: list[str]
    recommended_actions: list[str]


_DRIVER_HINTS = {
    "sla_breach_pct": "Prep delays or active rider shortfall pushing deliveries beyond 42 min.",
    "avg_fulfillment_min": "Increased kitchen prep time or peak-hour fleet congestion.",
    "cancel_pct": "Customer cancellations driven by ETA spikes or stockouts.",
    "checkout_conv_pct": "Possible checkout fee, promo eligibility, or payment-step friction.",
    "orders": "Demand dip or store availability throttle affecting order volume.",
}

_ACTION_HINTS = {
    "sla_breach_pct": "Activate surge tier-1 rider incentive and audit worst clusters.",
    "avg_fulfillment_min": "Trigger merchant check-in alerts and temporarily cap delivery radius.",
    "cancel_pct": "Investigate unassigned-order queue and rebalance active shift staffing.",
    "checkout_conv_pct": "Audit recent fee/coupon config changes and review checkout funnel drop-off.",
    "orders": "Verify live store uptime and compare promo elasticity against prior 14-day baseline.",
}


def build_incident_brief(alerts: list[AnomalyAlert]) -> IncidentBrief:
    if not alerts:
        return IncidentBrief(
            headline="All monitored KPIs are within normal 14-day baseline ranges.",
            total_alerts=0,
            critical_count=0,
            affected_cities=[],
            likely_drivers=[],
            recommended_actions=["Continue standard monitoring."],
        )

    critical = [a for a in alerts if a.severity == "CRITICAL"]
    cities = sorted({a.city for a in alerts})
    metrics = sorted({a.metric for a in alerts})
    top = alerts[0]
    headline = (
        f"{len(alerts)} KPI anomaly alert(s) detected ({len(critical)} CRITICAL). "
        f"Top alert: {top.city} {top.metric} {top.direction} to {top.current_value} "
        f"(baseline {top.baseline_mean}, z={top.z_score:+.2f}) on {top.date}."
    )
    return IncidentBrief(
        headline=headline,
        total_alerts=len(alerts),
        critical_count=len(critical),
        affected_cities=cities,
        likely_drivers=[_DRIVER_HINTS[m] for m in metrics if m in _DRIVER_HINTS],
        recommended_actions=[_ACTION_HINTS[m] for m in metrics if m in _ACTION_HINTS],
    )


def answer_copilot_question(question: str, df: pd.DataFrame, alerts: list[AnomalyAlert]) -> str:
    """Grounded deterministic KPI copilot (swap in LLM narration cleanly via alerts/brief JSON)."""
    q = question.lower()
    if any(k in q for k in ["brief", "summary", "incident", "overview", "today"]):
        brief = build_incident_brief(alerts)
        return (
            f"**{brief.headline}**\n\n"
            f"- **Affected cities:** {', '.join(brief.affected_cities) or 'None'}\n"
            f"- **Recommended actions:**\n"
            + "\n".join(f"  - {act}" for act in brief.recommended_actions)
        )

    if "critical" in q:
        crit = [a for a in alerts if a.severity == "CRITICAL"]
        if not crit:
            return "No CRITICAL anomalies detected in the current window."
        return "\n".join(
            f"- **{a.date} | {a.city} | `{a.metric}`**: {a.current_value} vs baseline {a.baseline_mean} "
            f"(z={a.z_score:+.2f}) — clusters: {', '.join(a.top_affected_clusters)}"
            for a in crit[:8]
        )

    if any(k in q for k in ["sla", "worst city", "highest sla", "delay"]):
        recent = df[df["date"] == df["date"].max()]
        sla_alerts = [a for a in alerts if a.metric == "sla_breach_pct"]
        if sla_alerts:
            top = max(sla_alerts, key=lambda x: x.current_value)
            return (
                f"Worst recent SLA anomaly: **{top.city}** on `{top.date}` at **{top.current_value}%** "
                f"(14-day baseline `{top.baseline_mean}%`, z=`{top.z_score:+.2f}`). "
                f"Top affected clusters: {', '.join(top.top_affected_clusters)}."
            )
        by_city = recent.groupby("city")["sla_breach_pct"].mean().sort_values(ascending=False)
        return f"Latest-day highest SLA breach rate: **{by_city.index[0]}** at **{by_city.iloc[0]:.2f}%**."

    if "conversion" in q or "checkout" in q:
        conv_alerts = [a for a in alerts if a.metric == "checkout_conv_pct"]
        if conv_alerts:
            top = conv_alerts[0]
            return (
                f"Checkout conversion alert in **{top.city}** on `{top.date}`: dropped to **{top.current_value}%** "
                f"(baseline `{top.baseline_mean}%`, z=`{top.z_score:+.2f}`). "
                f"Suggested action: {_ACTION_HINTS['checkout_conv_pct']}"
            )
        return "Checkout conversion is within normal baseline bounds across all cities."

    avg_aov = df["aov_inr"].mean()
    total_orders = int(df["orders"].sum())
    return (
        f"Across {df['date'].nunique()} days and {df['cluster_id'].nunique()} clusters: "
        f"**{total_orders:,} total orders**, **INR {avg_aov:.2f} avg AOV**, and **{len(alerts)} active anomaly alerts**. "
        "Try asking about `critical anomalies`, `worst SLA city`, `checkout conversion`, or `incident brief`."
    )
