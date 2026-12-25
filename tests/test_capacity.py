"""Tests for Microsoft Fabric capacity SKU and Direct Lake guardrail sizer."""

from __future__ import annotations

import pytest

from fabricops.capacity import evaluate_direct_lake_fit


def test_f64_direct_lake_fit_and_fallback() -> None:
    ok = evaluate_direct_lake_fit("F64", model_memory_gb=12.0, parquet_files=120, row_groups=240, rows_millions=450.0)
    assert ok["direct_lake_eligible"] is True
    assert ok["fallback_mode"] == "DirectLake"
    assert ok["monthly_reserved_est_usd"] < ok["monthly_payg_usd"]

    fallback = evaluate_direct_lake_fit("F64", model_memory_gb=30.0, parquet_files=1500, row_groups=1500, rows_millions=2000.0)
    assert fallback["direct_lake_eligible"] is False
    assert fallback["fallback_mode"] == "DirectQuery_Fallback"
    assert len(fallback["guardrail_breaches"]) == 4


def test_unknown_sku_rejected() -> None:
    with pytest.raises(ValueError):
        evaluate_direct_lake_fit("F999", 1.0, 1, 1, 1.0)
