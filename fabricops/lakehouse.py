"""Zero-dependency Microsoft Fabric Medallion Lakehouse & Semantic Model Auditor."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class LakehouseTable:
    name: str
    layer: str  # bronze | silver | gold
    v_order_enabled: bool
    avg_parquet_mb: float
    small_file_count: int
    has_rls_or_cls: bool = False


def audit_lakehouse_governance(tables: Sequence[LakehouseTable]) -> Dict[str, Any]:
    """Audit Fabric Lakehouse Delta tables for V-Order, compaction, and Gold security hygiene."""
    findings: List[Dict[str, str]] = []
    penalty = 0.0

    for tbl in tables:
        if tbl.layer == "gold" and not tbl.v_order_enabled:
            findings.append({"table": tbl.name, "severity": "high", "code": "GOLD_NO_VORDER", "detail": "Gold Delta table should enable V-Order for Direct Lake read speed"})
            penalty += 15.0
        if tbl.avg_parquet_mb < 32.0 and tbl.small_file_count > 100:
            findings.append({"table": tbl.name, "severity": "high", "code": "SMALL_FILE_PROBLEM", "detail": f"{tbl.small_file_count} small parquet files ({tbl.avg_parquet_mb}MB avg) - run OPTIMIZE"})
            penalty += 18.0
        if tbl.layer == "gold" and not tbl.has_rls_or_cls:
            findings.append({"table": tbl.name, "severity": "medium", "code": "GOLD_NO_RLS", "detail": "Gold serving table has no RLS/CLS policy declared"})
            penalty += 10.0

    score = max(0.0, round(100.0 - penalty, 2))
    core = {
        "table_count": len(tables),
        "finding_count": len(findings),
        "governance_score": score,
        "status": "OPTIMIZED" if score >= 85.0 else "OPTIMIZE_RECOMMENDED",
        "findings": findings,
        "tables": [asdict(t) for t in tables],
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}


def sample_lakehouse_tables() -> List[LakehouseTable]:
    return [
        LakehouseTable("raw_events", "bronze", False, 128.0, 20, False),
        LakehouseTable("clean_orders", "silver", True, 256.0, 12, False),
        LakehouseTable("fact_revenue", "gold", True, 512.0, 8, True),
    ]
