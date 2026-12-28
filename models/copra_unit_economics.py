#!/usr/bin/env python3
"""Batch-level copra economics calculator. Standard library only."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
from dataclasses import dataclass
from dataclasses import replace as dataclass_replace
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


def _parse_date(value: Any, field: str) -> dt.date:
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO date (YYYY-MM-DD): {value!r}") from exc


@dataclass(frozen=True)
class BatchInput:
    batch_id: str
    saleable_copra_kg: float
    copra_price_idr_per_kg: float
    byproduct_revenue_idr: float
    costs_idr: dict[str, float]
    status: str = "UNSPECIFIED"
    dispatched_copra_kg: float | None = None
    kernel_input_kg: float | None = None
    moisture_pct: float | None = None
    target_moisture_pct: float | None = None
    sale_date: dt.date | None = None
    payment_date: dt.date | None = None
    deductions_idr: float = 0.0

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> BatchInput:
        try:
            costs = payload.get("costs_idr", {})
            if not isinstance(costs, dict):
                raise ValueError("costs_idr must be an object")
            unknown = sorted(set(costs) - set(COST_KEYS))
            if unknown:
                raise ValueError(
                    f"unknown costs_idr keys: {', '.join(unknown)} "
                    f"(allowed: {', '.join(COST_KEYS)})"
                )
            normalised = {key: float(costs.get(key, 0) or 0) for key in COST_KEYS}
            batch = cls(
                batch_id=str(payload["batch_id"]),
                saleable_copra_kg=float(payload["saleable_copra_kg"]),
                copra_price_idr_per_kg=float(payload["copra_price_idr_per_kg"]),
                byproduct_revenue_idr=float(payload.get("byproduct_revenue_idr", 0) or 0),
                costs_idr=normalised,
                status=str(payload.get("status", "UNSPECIFIED")),
                dispatched_copra_kg=_optional_float(payload, "dispatched_copra_kg"),
                kernel_input_kg=_optional_float(payload, "kernel_input_kg"),
                moisture_pct=_optional_float(payload, "moisture_pct"),
                target_moisture_pct=_optional_float(payload, "target_moisture_pct"),
                sale_date=_optional_date(payload, "sale_date"),
                payment_date=_optional_date(payload, "payment_date"),
                deductions_idr=float(payload.get("deductions_idr", 0) or 0),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid batch input: {exc}") from exc

        if not batch.batch_id.strip():
            raise ValueError("batch_id must not be empty")
        numeric = {
            "saleable_copra_kg": batch.saleable_copra_kg,
            "copra_price_idr_per_kg": batch.copra_price_idr_per_kg,
            "byproduct_revenue_idr": batch.byproduct_revenue_idr,
            **batch.costs_idr,
        }
        non_finite = [name for name, value in numeric.items() if not math.isfinite(value)]
        if non_finite:
            raise ValueError(f"values must be finite numbers: {', '.join(non_finite)}")
        if batch.saleable_copra_kg <= 0:
            raise ValueError("saleable_copra_kg must be greater than zero")
        if batch.copra_price_idr_per_kg < 0 or batch.byproduct_revenue_idr < 0:
            raise ValueError("prices and revenue cannot be negative")
        if not math.isfinite(batch.deductions_idr) or batch.deductions_idr < 0:
            raise ValueError("deductions_idr must be a finite, non-negative number")
        if any(value < 0 for value in batch.costs_idr.values()):
            raise ValueError("cost values cannot be negative")
        if batch.dispatched_copra_kg is not None:
            if batch.dispatched_copra_kg <= 0:
                raise ValueError("dispatched_copra_kg must be greater than zero")
            if batch.saleable_copra_kg > batch.dispatched_copra_kg:
                raise ValueError("saleable (accepted) weight cannot exceed dispatched weight")
        if batch.kernel_input_kg is not None and batch.kernel_input_kg <= 0:
            raise ValueError("kernel_input_kg must be greater than zero")
        moisture_fields = (
            ("moisture_pct", batch.moisture_pct),
            ("target_moisture_pct", batch.target_moisture_pct),
        )
        for name, value in moisture_fields:
            if value is not None and not 0 <= value < 100:
                raise ValueError(f"{name} must be between 0 inclusive and 100 exclusive")
        if (batch.moisture_pct is None) != (batch.target_moisture_pct is None):
            raise ValueError("moisture_pct and target_moisture_pct must be provided together")
        if (batch.sale_date is None) != (batch.payment_date is None):
            raise ValueError("sale_date and payment_date must be provided together")
        if (
            batch.payment_date is not None
            and batch.sale_date is not None
            and batch.payment_date < batch.sale_date
        ):
            raise ValueError("payment_date cannot be before sale_date")
        return batch

    def replace(self, **changes: Any) -> BatchInput:
        return dataclass_replace(self, **changes)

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
    def realised_price_idr_per_kg(self) -> float:
        return self.copra_price_idr_per_kg

    @property
    def break_even_copra_price_idr_per_kg(self) -> float:
        return (self.fully_loaded_cost_idr - self.byproduct_revenue_idr) / self.saleable_copra_kg

    @property
    def operating_margin_pct(self) -> float | None:
        if self.total_revenue_idr == 0:
            return None
        return self.operating_result_idr / self.total_revenue_idr * 100

    @property
    def net_revenue_idr(self) -> float:
        """Total revenue the buyer owes after deductions."""
        return self.total_revenue_idr - self.deductions_idr

    @property
    def net_received_idr(self) -> float:
        """Operating result after buyer deductions (claims, penalties, freight)."""
        return self.operating_result_idr - self.deductions_idr

    def dry_basis(self, price_basis: str = "unit_price") -> BatchInput:
        """Restate the batch at the target moisture.

        Weight shrinks to the moisture-normalised kg. With price_basis="unit_price"
        the price per kg rises so the copra revenue is unchanged; with
        price_basis="target_moisture" the quoted price per kg is kept, which is what
        a buyer pays when they price the accepted dry weight.
        """
        normalised = self.moisture_normalised_kg
        if normalised is None or self.target_moisture_pct is None:
            raise ValueError("dry_basis needs moisture_pct and target_moisture_pct")
        if price_basis == "unit_price":
            price = self.copra_revenue_idr / normalised
        elif price_basis == "target_moisture":
            price = self.copra_price_idr_per_kg
        else:
            raise ValueError('price_basis must be "unit_price" or "target_moisture"')
        return self.replace(
            saleable_copra_kg=normalised,
            copra_price_idr_per_kg=price,
            moisture_pct=self.target_moisture_pct,
        )

    def cost_drivers(self) -> list[dict[str, object]]:
        """Every cost key with its value and share of the fully loaded cost."""
        total = self.fully_loaded_cost_idr
        rows = [
            {
                "key": key,
                "cost_idr": value,
                "share_pct": (value / total * 100) if total > 0 else 0.0,
            }
            for key, value in self.costs_idr.items()
        ]
        return sorted(rows, key=lambda row: -row["cost_idr"])

    def cost_per_kg_breakdown(self) -> dict[str, float]:
        return {key: value / self.saleable_copra_kg for key, value in self.costs_idr.items()}

    @property
    def acceptance_rate_pct(self) -> float | None:
        if self.dispatched_copra_kg is None:
            return None
        return self.saleable_copra_kg / self.dispatched_copra_kg * 100

    @property
    def rejected_kg(self) -> float | None:
        if self.dispatched_copra_kg is None:
            return None
        return self.dispatched_copra_kg - self.saleable_copra_kg

    @property
    def copra_yield_pct(self) -> float | None:
        if self.kernel_input_kg is None:
            return None
        return self.saleable_copra_kg / self.kernel_input_kg * 100

    @property
    def moisture_normalised_kg(self) -> float | None:
        if self.moisture_pct is None or self.target_moisture_pct is None:
            return None
        return estimated_weight_at_target_moisture(
            self.saleable_copra_kg, self.moisture_pct, self.target_moisture_pct
        )

    @property
    def cash_collection_days(self) -> int | None:
        if self.sale_date is None or self.payment_date is None:
            return None
        return (self.payment_date - self.sale_date).days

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
            "deductions_idr": round(self.deductions_idr, 2),
            "net_received_idr": round(self.net_received_idr, 2),
            "cost_per_saleable_kg_idr": round(self.cost_per_saleable_kg_idr, 2),
            "break_even_copra_price_idr_per_kg": round(self.break_even_copra_price_idr_per_kg, 2),
            "operating_margin_pct": (
                None if self.operating_margin_pct is None else round(self.operating_margin_pct, 2)
            ),
            "acceptance_rate_pct": _round_or_none(self.acceptance_rate_pct),
            "rejected_kg": _round_or_none(self.rejected_kg),
            "copra_yield_pct": _round_or_none(self.copra_yield_pct),
            "moisture_normalised_kg": _round_or_none(self.moisture_normalised_kg),
            "cash_collection_days": self.cash_collection_days,
            "sale_date": None if self.sale_date is None else self.sale_date.isoformat(),
            "payment_date": None if self.payment_date is None else self.payment_date.isoformat(),
        }


def _optional_float(payload: dict[str, Any], key: str) -> float | None:
    value = payload.get(key)
    if value is None:
        return None
    return float(value)


def _optional_date(payload: dict[str, Any], key: str) -> dt.date | None:
    value = payload.get(key)
    if value is None:
        return None
    return _parse_date(value, key)


def _round_or_none(value: float | None, digits: int = 3) -> float | None:
    return None if value is None else round(value, digits)


def estimated_weight_at_target_moisture(
    observed_weight_kg: float,
    observed_moisture_pct: float,
    target_moisture_pct: float,
) -> float:
    """Estimate weight at a target wet-basis moisture, assuming dry solids are conserved."""
    if observed_weight_kg < 0:
        raise ValueError("observed_weight_kg cannot be negative")
    moisture_values = (
        ("observed_moisture_pct", observed_moisture_pct),
        ("target_moisture_pct", target_moisture_pct),
    )
    for name, value in moisture_values:
        if not 0 <= value < 100:
            raise ValueError(f"{name} must be between 0 inclusive and 100 exclusive")
    dry_solids_kg = observed_weight_kg * (1 - observed_moisture_pct / 100)
    return dry_solids_kg / (1 - target_moisture_pct / 100)


def single_report(batch: BatchInput, as_of: dt.date | None = None) -> dict[str, Any]:
    report = batch.report()
    if as_of is not None:
        paid = batch.payment_date is not None and batch.payment_date <= as_of
        report["as_of"] = as_of.isoformat()
        report["cash_collected_idr"] = round(batch.net_revenue_idr, 2) if paid else 0.0
        report["receivables_idr"] = round(0.0 if paid else batch.net_revenue_idr, 2)
    return report


# --- sensitivity analysis -----------------------------------------------------------


SCENARIO_KEYS = frozenset(
    {
        "name",
        "yield_delta_pp",
        "saleable_kg_delta_pct",
        "acceptance_rate_pct",
        "copra_price_delta_pct",
        "copra_price_delta_idr",
        "byproduct_revenue_idr",
        "raw_material_delta_pct",
        "drying_energy_delta_pct",
        "labour_delta_pct",
        "transport_delta_pct",
        "quality_cost_delta_idr",
        "overhead_delta_pct",
        "collection_days_delta",
    }
)


def _apply_scenario(batch: BatchInput, scenario: dict[str, Any]) -> BatchInput:
    unknown = sorted(set(scenario) - SCENARIO_KEYS)
    if unknown:
        raise ValueError(
            f"unknown scenario keys: {', '.join(unknown)} "
            f"(allowed: {', '.join(sorted(SCENARIO_KEYS))})"
        )
    changes: dict[str, Any] = {}

    def scale(value: float, pct_key: str, absolute_key: str | None = None) -> float:
        result = value
        if pct_key in scenario:
            result *= 1 + float(scenario[pct_key]) / 100
        if absolute_key and absolute_key in scenario:
            result += float(scenario[absolute_key])
        return result

    if "yield_delta_pp" in scenario:
        if batch.kernel_input_kg is None:
            raise ValueError("yield_delta_pp needs a batch with kernel_input_kg")
        new_yield = batch.saleable_copra_kg / batch.kernel_input_kg * 100 + float(
            scenario["yield_delta_pp"]
        )
        saleable = batch.kernel_input_kg * new_yield / 100
    else:
        saleable = scale(batch.saleable_copra_kg, "saleable_kg_delta_pct")
    if saleable <= 0:
        raise ValueError(f"scenario {scenario.get('name')!r} produces non-positive saleable weight")
    changes["saleable_copra_kg"] = saleable

    if batch.dispatched_copra_kg is not None:
        dispatched = batch.dispatched_copra_kg
        if "acceptance_rate_pct" in scenario:
            dispatched = saleable / (float(scenario["acceptance_rate_pct"]) / 100)
        changes["dispatched_copra_kg"] = dispatched
        if saleable > dispatched:
            raise ValueError(
                f"scenario {scenario.get('name')!r} produces accepted weight above dispatched"
            )

    price = scale(batch.copra_price_idr_per_kg, "copra_price_delta_pct", "copra_price_delta_idr")
    changes["copra_price_idr_per_kg"] = price
    if changes["copra_price_idr_per_kg"] < 0:
        raise ValueError(f"scenario {scenario.get('name')!r} produces a negative copra price")
    if "byproduct_revenue_idr" in scenario:
        changes["byproduct_revenue_idr"] = float(scenario["byproduct_revenue_idr"])

    costs = dict(batch.costs_idr)
    for key, pct_key in (
        ("raw_material", "raw_material_delta_pct"),
        ("drying_energy", "drying_energy_delta_pct"),
        ("labour", "labour_delta_pct"),
        ("transport", "transport_delta_pct"),
    ):
        if pct_key in scenario:
            costs[key] = costs[key] * (1 + float(scenario[pct_key]) / 100)
    if "quality_cost_delta_idr" in scenario:
        costs["quality"] = costs["quality"] + float(scenario["quality_cost_delta_idr"])
    if "overhead_delta_pct" in scenario:
        costs["overhead_allocation"] *= 1 + float(scenario["overhead_delta_pct"]) / 100
    if any(value < 0 for value in costs.values()):
        raise ValueError(f"scenario {scenario.get('name')!r} produces a negative cost")
    changes["costs_idr"] = costs

    has_dates = batch.payment_date is not None and batch.sale_date is not None
    if has_dates and "collection_days_delta" in scenario:
        delay = dt.timedelta(days=int(scenario["collection_days_delta"]))
        changes["payment_date"] = batch.payment_date + delay

    return batch.replace(**changes)


def run_sensitivity(batch: BatchInput, scenarios: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    base = batch.operating_result_idr
    for scenario in scenarios:
        if not isinstance(scenario, dict) or "name" not in scenario:
            raise ValueError("each scenario must be an object with a 'name'")
        changed = _apply_scenario(batch, scenario)
        rows.append(
            {
                "scenario": str(scenario["name"]),
                "saleable_copra_kg": round(changed.saleable_copra_kg, 3),
                "operating_result_idr": round(changed.operating_result_idr, 2),
                "delta_vs_base_idr": round(changed.operating_result_idr - base, 2),
                "contribution_idr": round(changed.contribution_idr, 2),
                "break_even_copra_price_idr_per_kg": round(
                    changed.break_even_copra_price_idr_per_kg, 2
                ),
                "cash_collection_days": changed.cash_collection_days,
            }
        )
    return rows


def default_scenarios(batch: BatchInput) -> list[dict[str, Any]]:
    """Scenarios from docs/05-copra-unit-economics.md 'Sensitivity cases to run'."""
    scenarios: list[dict[str, Any]] = []
    for pct in (5, 10, 15):
        scenarios.append({"name": f"raw material +{pct}%", "raw_material_delta_pct": pct})
    for pct in (5, 10, 15):
        scenarios.append({"name": f"copra price -{pct}%", "copra_price_delta_pct": -pct})
    for points in (2, 5, 10):
        if batch.kernel_input_kg is not None:
            scenarios.append({"name": f"saleable yield -{points}pp", "yield_delta_pp": -points})
        else:
            scenarios.append(
                {"name": f"saleable yield -{points}pp", "saleable_kg_delta_pct": -points}
            )
    for pct in (10, 20):
        scenarios.append({"name": f"drying +{pct}%", "drying_energy_delta_pct": pct})
    quality_penalty = 500 * batch.saleable_copra_kg
    scenarios.append(
        {"name": "quality penalty IDR 500/kg", "quality_cost_delta_idr": quality_penalty}
    )
    for days in (7, 14, 30):
        scenarios.append({"name": f"payment +{days} days", "collection_days_delta": days})
    scenarios.append({"name": "by-product zero", "byproduct_revenue_idr": 0})
    return scenarios


# --- monthly aggregation ------------------------------------------------------------


def aggregate_batches(batches: list[BatchInput], as_of: dt.date | None = None) -> dict[str, Any]:
    if not batches:
        raise ValueError("aggregate_batches requires at least one batch")
    ids = [b.batch_id for b in batches]
    duplicates = sorted({bid for bid in ids if ids.count(bid) > 1})
    if duplicates:
        raise ValueError(f"duplicate batch_id values: {', '.join(duplicates)}")

    total_kg = sum(b.saleable_copra_kg for b in batches)
    total_revenue = sum(b.total_revenue_idr for b in batches)
    total_cost = sum(b.fully_loaded_cost_idr for b in batches)
    operating = total_revenue - total_cost

    dispatched = [b for b in batches if b.dispatched_copra_kg is not None]
    with_dates = [b for b in batches if b.cash_collection_days is not None]
    dated_revenue = sum(b.total_revenue_idr for b in with_dates)
    if with_dates and dated_revenue > 0:
        weighted_days = (
            sum(b.cash_collection_days * b.total_revenue_idr for b in with_dates) / dated_revenue
        )
    else:
        weighted_days = None

    summary: dict[str, Any] = {
        "batch_count": len(batches),
        "total_saleable_kg": round(total_kg, 3),
        "total_revenue_idr": round(total_revenue, 2),
        "total_direct_cost_idr": round(sum(b.direct_cost_idr for b in batches), 2),
        "total_cost_idr": round(total_cost, 2),
        "operating_result_idr": round(operating, 2),
        "weighted_margin_pct": round(operating / total_revenue * 100, 7) if total_revenue else None,
        "weighted_realised_price_idr_per_kg": round(
            sum(b.copra_revenue_idr for b in batches) / total_kg, 7
        ),
        "weighted_cost_per_kg_idr": round(total_cost / total_kg, 7),
        "weighted_break_even_price_idr_per_kg": round(
            (total_cost - sum(b.byproduct_revenue_idr for b in batches)) / total_kg, 2
        ),
        "weighted_avg_collection_days": None if weighted_days is None else round(weighted_days, 7),
        "batches": [
            {
                "batch_id": b.batch_id,
                "saleable_copra_kg": round(b.saleable_copra_kg, 3),
                "operating_result_idr": round(b.operating_result_idr, 2),
                "margin_pct": (
                    None if b.operating_margin_pct is None else round(b.operating_margin_pct, 2)
                ),
                "cash_collection_days": b.cash_collection_days,
            }
            for b in batches
        ],
        "acceptance_rate_pct": None
        if not dispatched
        else round(
            sum(b.saleable_copra_kg for b in dispatched)
            / sum(b.dispatched_copra_kg for b in dispatched)
            * 100,
            7,
        ),
    }

    if as_of is not None:
        net_total = sum(b.net_revenue_idr for b in batches)
        collected = sum(
            b.net_revenue_idr
            for b in batches
            if b.payment_date is not None and b.payment_date <= as_of
        )
        summary["as_of"] = as_of.isoformat()
        summary["cash_collected_idr"] = round(collected, 2)
        summary["receivables_idr"] = round(net_total - collected, 2)
    return summary


# --- IO -----------------------------------------------------------------------------


def load_batch(path: Path) -> BatchInput:
    return load_batches(path)[0]


def load_batches(path: Path) -> list[BatchInput]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"Could not read input file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Input file is not valid JSON: {exc}") from exc
    if isinstance(payload, dict):
        return [BatchInput.from_dict(payload)]
    if isinstance(payload, list) and payload and all(isinstance(item, dict) for item in payload):
        return [BatchInput.from_dict(item) for item in payload]
    raise ValueError("Input JSON must be a batch object or a non-empty list of batch objects")


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate batch-level copra unit economics")
    parser.add_argument("--input", required=True, type=Path, help="Path to a batch JSON file")
    parser.add_argument(
        "--sensitivity", action="store_true", help="Also run the documented sensitivity scenarios"
    )
    parser.add_argument(
        "--as-of",
        type=dt.date.fromisoformat,
        default=None,
        help="Date for cash/receivables split (YYYY-MM-DD)",
    )
    args = parser.parse_args()
    try:
        batches = load_batches(args.input)
    except ValueError as exc:
        parser.error(str(exc))

    if len(batches) == 1:
        output: dict[str, Any] = single_report(batches[0], as_of=args.as_of)
        if args.sensitivity:
            output["sensitivity"] = run_sensitivity(batches[0], default_scenarios(batches[0]))
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return 0

    summary = aggregate_batches(batches, as_of=args.as_of)
    if args.sensitivity:
        summary["sensitivity"] = [
            {"batch_id": b.batch_id, "scenarios": run_sensitivity(b, default_scenarios(b))}
            for b in batches
        ]
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
