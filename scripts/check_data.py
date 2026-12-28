#!/usr/bin/env python3
"""Check the raw CSVs in data/raw against the evidence rules in docs/08 and AGENTS.md.

Standard library only. Exit code 1 lists every problem found.
"""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# file -> (required columns, columns that may be blank)
SCHEMAS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "copra_export_destinations_2024.csv": (
        (
            "year",
            "reporter",
            "product",
            "hs_code",
            "partner",
            "quantity_kg",
            "trade_value_usd",
            "source_name",
            "source_url",
            "status",
        ),
        (),
    ),
    "copra_price_observations.csv": (
        (
            "observation_date",
            "publication_date",
            "country",
            "product",
            "price_basis",
            "value",
            "currency",
            "unit",
            "source_name",
            "source_url",
            "status",
        ),
        ("province", "grade"),
    ),
    "product_taxonomy.csv": (
        ("product", "relationship_to_copra", "verification_status"),
        (),
    ),
    "sector_indicators.csv": (
        (
            "indicator",
            "observation_period",
            "publication_date",
            "geography",
            "product",
            "value",
            "unit",
            "status",
            "source_name",
            "source_url",
        ),
        ("hs_code", "currency"),
    ),
}

ALLOWED_STATUS = {"VERIFIED", "PROVISIONAL", "ESTIMATE", "ASSUMPTION", "SIMULATION"}
NUMERIC = {"value", "quantity_kg", "trade_value_usd", "year"}


def validate_rows(name: str, rows: list[dict[str, str]]) -> list[str]:
    problems: list[str] = []
    if name not in SCHEMAS:
        return [f"{name}: no schema registered"]
    required, optional = SCHEMAS[name]
    if not rows:
        return [f"{name}: file has no data rows"]
    missing = [col for col in required if col not in rows[0]]
    if missing:
        problems.append(f"{name}: missing columns {', '.join(missing)}")
        return problems

    seen: set[tuple[str, ...]] = set()
    for index, row in enumerate(rows, start=2):
        where = f"{name} line {index}"
        for col in required:
            if col not in optional and not (row.get(col) or "").strip():
                problems.append(f"{where}: {col} is empty")
        for col, value in row.items():
            if col in NUMERIC and (value or "").strip():
                try:
                    float(value)
                except ValueError:
                    problems.append(f"{where}: {col} is not numeric: {value!r}")
        for col in ("observation_date", "publication_date"):
            value = (row.get(col) or "").strip()
            if value:
                try:
                    dt.date.fromisoformat(value)
                except ValueError:
                    problems.append(f"{where}: {col} is not an ISO date: {value!r}")
        url = (row.get("source_url") or "").strip()
        if url and not url.startswith(("https://", "http://")):
            problems.append(f"{where}: source_url must be http(s): {url!r}")
        status = (row.get("status") or "").strip()
        if status and status.split("_")[0] not in ALLOWED_STATUS:
            problems.append(f"{where}: unknown status {status!r}")
        key = tuple((row.get(col) or "").strip() for col in required)
        if key in seen:
            problems.append(f"{where}: duplicate row")
        seen.add(key)
    return problems


def validate_file(path: Path) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return validate_rows(path.name, rows)


def main() -> int:
    problems: list[str] = []
    for path in sorted(RAW.glob("*.csv")):
        problems.extend(validate_file(path))
    if problems:
        print("\n".join(problems))
        return 1
    print(f"All raw CSVs valid ({len(list(RAW.glob('*.csv')))} files).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
