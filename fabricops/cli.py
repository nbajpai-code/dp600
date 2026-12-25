"""Command-line interface for fabricops (Microsoft Fabric CU sizer & Lakehouse auditor)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from fabricops import __version__
from fabricops.capacity import evaluate_direct_lake_fit
from fabricops.lakehouse import audit_lakehouse_governance, sample_lakehouse_tables


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fabricops-cli", description="Microsoft Fabric (DP-600) Capacity & Lakehouse CLI")
    parser.add_argument("--version", action="version", version=f"fabricops-cli {__version__}")
    sub = parser.add_subparsers(dest="command")
    sku_p = sub.add_parser("check-sku", help="Check Fabric SKU Direct Lake guardrails")
    sku_p.add_argument("--sku", default="F64")
    sku_p.add_argument("--memory-gb", type=float, default=12.0)
    sub.add_parser("audit-lakehouse", help="Audit sample Medallion Lakehouse governance")

    args = parser.parse_args(argv)
    if args.command == "check-sku":
        result = evaluate_direct_lake_fit(args.sku, args.memory_gb, parquet_files=120, row_groups=240, rows_millions=450.0)
    elif args.command == "audit-lakehouse":
        result = audit_lakehouse_governance(sample_lakehouse_tables())
    else:
        parser.print_help()
        return 0
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
