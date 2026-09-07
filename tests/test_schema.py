import json

import pytest

from pdf_extractor.prompt_engine import parse_json_safely
from pdf_extractor.schema import FinancialMetrics


def test_financial_metrics_normalizes_edge_cases():
    metrics = FinancialMetrics(
        revenue="$48,500,000",
        operating_expenses="(12,000)",
        operating_margin="15.4%",
        net_margin=8.2,
    )

    assert metrics.revenue == 48_500_000.0
    assert metrics.operating_expenses == -12_000.0
    assert metrics.operating_margin == 0.154
    assert metrics.net_margin == pytest.approx(0.082)


def test_parse_json_safely_validates_model_output():
    payload = json.dumps({"revenue": "48.5", "net_margin": "8%"})

    parsed = parse_json_safely(payload)

    assert parsed["revenue"] == 48.5
    assert parsed["net_margin"] == 0.08
