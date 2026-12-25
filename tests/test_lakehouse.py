"""Tests for Fabric Medallion Lakehouse governance auditor."""

from __future__ import annotations

from fabricops.lakehouse import (
    LakehouseTable,
    audit_lakehouse_governance,
    sample_lakehouse_tables,
)


def test_clean_medallion_lakehouse_scores_100() -> None:
    report = audit_lakehouse_governance(sample_lakehouse_tables())
    assert report["governance_score"] == 100.0
    assert report["status"] == "OPTIMIZED"
    assert len(report["attestation_sha256"]) == 64


def test_unoptimized_gold_table_flagged() -> None:
    bad = [LakehouseTable("fact_sales", "gold", v_order_enabled=False, avg_parquet_mb=4.0, small_file_count=400, has_rls_or_cls=False)]
    report = audit_lakehouse_governance(bad)
    codes = {f["code"] for f in report["findings"]}
    assert {"GOLD_NO_VORDER", "SMALL_FILE_PROBLEM", "GOLD_NO_RLS"}.issubset(codes)
    assert report["status"] == "OPTIMIZE_RECOMMENDED"
