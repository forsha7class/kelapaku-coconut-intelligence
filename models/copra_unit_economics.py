#!/usr/bin/env python3
"""Batch-level copra economics calculator. Standard library only."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


COST_KEYS = (
    "raw_material",
    "labour",
    "drying_energy",
    "handling",
    "packaging",
    "transport",
    "quality",
    "other_variable",
    "overhead_allocation",
    "finance",
)
VARIABLE_COST_KEYS = (
    "raw_material",
    "labour",
    "drying_energy",
    "handling",
    "packaging",
    "transport",
    "quality",
    "other_variable",
)


@dataclass(frozen=True)
class BatchInput:
    batch_id: str
    saleable_copra_kg: float
    copra_price_idr_per_kg: float
    byproduct_revenue_idr: float
    costs_idr: dict[str, float]
    status: str = "UNSPECIFIED"

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "BatchInput":
        try:
            costs = payload.get("costs_idr", {})
            if not isinstance(costs, dict):
                raise ValueError("costs_idr must be an object")
            normalised = {key: float(costs.get(key, 0) or 0) for key in COST_KEYS}
            batch = cls(
                batch_id=str(payload["batch_id"]),
                saleable_copra_kg=float(payload["saleable_copra_kg"]),
                copra_price_idr_per_kg=float(payload["copra_price_idr_per_kg"]),
                byproduct_revenue_idr=float(payload.get("byproduct_revenue_idr", 0) or 0),
                costs_idr=normalised,
                status=str(payload.get("status", "UNSPECIFIED")),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid batch input: {exc}") from exc

        if not batch.batch_id.strip():
            raise ValueError("batch_id must not be empty")
        if batch.saleable_copra_kg <= 0:
            raise ValueError("saleable_copra_kg must be greater than zero")
        if batch.copra_price_idr_per_kg < 0 or batch.byproduct_revenue_idr < 0:
            raise ValueError("prices and revenue cannot be negative")
        if any(value < 0 for value in batch.costs_idr.values()):
            raise ValueError("cost values cannot be negative")
        return batch

    @property
    def copra_revenue_idr(self) -> float:
        return self.saleable_copra_kg * self.copra_price_idr_per_kg

    @property
    def total_revenue_idr(self) -> float:
        return self.copra_revenue_idr + self.byproduct_revenue_idr

    @property
    def direct_cost_idr(self) -> float:
        return sum(self.costs_idr[key] for key in VARIABLE_COST_KEYS)

    @property
    def fully_loaded_cost_idr(self) -> float:
        return sum(self.costs_idr.values())

    @property
    def operating_result_idr(self) -> float:
        return self.total_revenue_idr - self.fully_loaded_cost_idr

    @property
    def contribution_idr(self) -> float:
        return self.total_revenue_idr - self.direct_cost_idr

    @property
    def cost_per_saleable_kg_idr(self) -> float:
        return self.fully_loaded_cost_idr / self.saleable_copra_kg

    @property
    def break_even_copra_price_idr_per_kg(self) -> float:
        return (self.fully_loaded_cost_idr - self.byproduct_revenue_idr) / self.saleable_copra_kg

    @property
    def operating_margin_pct(self) -> float | None:
        if self.total_revenue_idr == 0:
            return None
        return self.operating_result_idr / self.total_revenue_idr * 100

    def report(self) -> dict[str, Any]:
        return {
            "batch_id": self.batch_id,
            "status": self.status,
            "saleable_copra_kg": round(self.saleable_copra_kg, 3),
            "copra_revenue_idr": round(self.copra_revenue_idr, 2),
            "byproduct_revenue_idr": round(self.byproduct_revenue_idr, 2),
            "total_revenue_idr": round(self.total_revenue_idr, 2),
            "direct_cost_idr": round(self.direct_cost_idr, 2),
            "fully_loaded_cost_idr": round(self.fully_loaded_cost_idr, 2),
            "contribution_idr": round(self.contribution_idr, 2),
            "operating_result_idr": round(self.operating_result_idr, 2),
            "cost_per_saleable_kg_idr": round(self.cost_per_saleable_kg_idr, 2),
            "break_even_copra_price_idr_per_kg": round(self.break_even_copra_price_idr_per_kg, 2),
            "operating_margin_pct": None if self.operating_margin_pct is None else round(self.operating_margin_pct, 2),
        }


def estimated_weight_at_target_moisture(
    observed_weight_kg: float,
    observed_moisture_pct: float,
    target_moisture_pct: float,
) -> float:
    """Estimate weight at a target wet-basis moisture, assuming dry solids are conserved."""
    if observed_weight_kg < 0:
        raise ValueError("observed_weight_kg cannot be negative")
    for name, value in (("observed_moisture_pct", observed_moisture_pct), ("target_moisture_pct", target_moisture_pct)):
        if not 0 <= value < 100:
            raise ValueError(f"{name} must be between 0 inclusive and 100 exclusive")
    dry_solids_kg = observed_weight_kg * (1 - observed_moisture_pct / 100)
    return dry_solids_kg / (1 - target_moisture_pct / 100)


def load_batch(path: Path) -> BatchInput:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"Could not read input file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Input file is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("Input JSON root must be an object")
    return BatchInput.from_dict(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate batch-level copra unit economics")
    parser.add_argument("--input", required=True, type=Path, help="Path to a batch JSON file")
    args = parser.parse_args()
    try:
        batch = load_batch(args.input)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(batch.report(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
