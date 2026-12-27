from pathlib import Path

import pandas as pd
import pytest

from analytics import calculate_kpis, load_operations_data

DATA = Path(__file__).parents[1] / "data" / "operations.csv"


def test_sample_data_loads_and_has_required_fields():
    frame = load_operations_data(DATA)
    assert len(frame) == 30
    assert frame["created_at"].notna().all()


def test_kpis_are_bounded_and_consistent():
    frame = load_operations_data(DATA)
    metrics = calculate_kpis(frame)
    assert metrics["total_requests"] == 30
    assert metrics["resolved_requests"] < metrics["total_requests"]
    assert 0 <= metrics["completion_rate"] <= 100
    assert 0 <= metrics["sla_attainment"] <= 100


def test_empty_frame_returns_zero_counts():
    frame = load_operations_data(DATA).iloc[0:0]
    metrics = calculate_kpis(frame)
    assert metrics["total_requests"] == 0
    assert metrics["completion_rate"] == 0
    assert metrics["sla_attainment"] == 0


def test_missing_column_is_rejected(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"request_id": ["1"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="Missing required columns"):
        load_operations_data(path)
