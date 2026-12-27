from __future__ import annotations

from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "request_id", "created_at", "resolved_at", "category", "team",
    "status", "priority", "sla_met", "customer_satisfaction",
}


def load_operations_data(path: str | Path) -> pd.DataFrame:
    """Load and validate the operations CSV."""
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    frame["created_at"] = pd.to_datetime(frame["created_at"], errors="coerce")
    frame["resolved_at"] = pd.to_datetime(frame["resolved_at"], errors="coerce")
    frame["sla_met"] = pd.to_numeric(frame["sla_met"], errors="coerce").fillna(0).astype(int)
    frame["customer_satisfaction"] = pd.to_numeric(
        frame["customer_satisfaction"], errors="coerce"
    )
    if frame["created_at"].isna().any():
        raise ValueError("created_at contains invalid or empty timestamps")
    if not frame["sla_met"].isin([0, 1]).all():
        raise ValueError("sla_met must contain only 0 or 1")
    return frame


def calculate_kpis(frame: pd.DataFrame) -> dict[str, float | int]:
    """Calculate headline operational metrics for the supplied filtered data."""
    total = int(len(frame))
    resolved = frame[frame["status"].str.casefold() == "resolved"]
    resolved_count = int(len(resolved))
    resolution_hours = (
        (resolved["resolved_at"] - resolved["created_at"]).dt.total_seconds() / 3600
    ).dropna()
    return {
        "total_requests": total,
        "resolved_requests": resolved_count,
        "completion_rate": (resolved_count / total * 100) if total else 0.0,
        "sla_attainment": (frame["sla_met"].mean() * 100) if total else 0.0,
        "average_resolution_hours": (
            float(resolution_hours.mean()) if not resolution_hours.empty else 0.0
        ),
        "average_satisfaction": (
            float(resolved["customer_satisfaction"].mean())
            if resolved["customer_satisfaction"].notna().any() else 0.0
        ),
    }
