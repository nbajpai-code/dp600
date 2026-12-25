"""Zero-dependency Microsoft Fabric Capacity (F2-F2048) & Direct Lake Guardrail Sizer.

Evaluates Microsoft Fabric SKU selection against Direct Lake guardrails:
- Max parquet files per table, max row groups per table, max rows per table (millions)
- Max semantic model memory (GB)
- Estimated monthly pay-as-you-go vs. reserved CU spend
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class FabricSku:
    name: str
    capacity_units: int
    max_memory_gb: int
    max_parquet_files: int
    max_row_groups: int
    max_rows_millions: int
    hourly_payg_usd: float


FABRIC_SKUS: Dict[str, FabricSku] = {
    "F2": FabricSku("F2", 2, 3, 1000, 1000, 300, 0.36),
    "F8": FabricSku("F8", 8, 3, 1000, 1000, 300, 1.44),
    "F64": FabricSku("F64", 64, 25, 1000, 1000, 1500, 11.52),
    "F128": FabricSku("F128", 128, 50, 10000, 10000, 6000, 23.04),
    "F256": FabricSku("F256", 256, 100, 10000, 10000, 12000, 46.08),
    "F512": FabricSku("F512", 512, 200, 10000, 10000, 24000, 92.16),
}


def evaluate_direct_lake_fit(
    sku_name: str,
    model_memory_gb: float,
    parquet_files: int,
    row_groups: int,
    rows_millions: float,
    hours_per_month: int = 730,
) -> Dict[str, Any]:
    """Check whether a semantic model stays in Direct Lake mode or falls back to DirectQuery."""
    key = sku_name.strip().upper()
    if key not in FABRIC_SKUS:
        raise ValueError(f"Unsupported Fabric SKU {sku_name!r}; expected one of {sorted(FABRIC_SKUS)}")
    if model_memory_gb <= 0 or parquet_files < 1 or row_groups < 1:
        raise ValueError("model_memory_gb, parquet_files, and row_groups must be positive")

    sku = FABRIC_SKUS[key]
    breaches = []
    if model_memory_gb > sku.max_memory_gb:
        breaches.append(f"memory {model_memory_gb}GB > {sku.max_memory_gb}GB")
    if parquet_files > sku.max_parquet_files:
        breaches.append(f"parquet_files {parquet_files} > {sku.max_parquet_files}")
    if row_groups > sku.max_row_groups:
        breaches.append(f"row_groups {row_groups} > {sku.max_row_groups}")
    if rows_millions > sku.max_rows_millions:
        breaches.append(f"rows {rows_millions}M > {sku.max_rows_millions}M")

    monthly_payg = round(sku.hourly_payg_usd * hours_per_month, 2)
    monthly_reserved = round(monthly_payg * 0.595, 2)

    return {
        "sku": asdict(sku),
        "direct_lake_eligible": len(breaches) == 0,
        "fallback_mode": "DirectLake" if not breaches else "DirectQuery_Fallback",
        "guardrail_breaches": breaches,
        "monthly_payg_usd": monthly_payg,
        "monthly_reserved_est_usd": monthly_reserved,
    }
