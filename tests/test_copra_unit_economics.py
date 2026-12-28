import datetime as dt
import unittest

from models.copra_unit_economics import (
    COST_KEYS,
    BatchInput,
    aggregate_batches,
    default_scenarios,
    estimated_weight_at_target_moisture,
    run_sensitivity,
    single_report,
)


class CopraUnitEconomicsTests(unittest.TestCase):
    def make_batch(self):
        return BatchInput.from_dict(
            {
                "batch_id": "TEST-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "byproduct_revenue_idr": 50000,
                "costs_idr": {
                    "raw_material": 500000,
                    "labour": 100000,
                    "drying_energy": 50000,
                    "overhead_allocation": 25000,
                    "finance": 5000,
                },
            }
        )

    def test_revenue_and_cost(self):
        batch = self.make_batch()
        self.assertEqual(batch.copra_revenue_idr, 1200000)
        self.assertEqual(batch.total_revenue_idr, 1250000)
        self.assertEqual(batch.fully_loaded_cost_idr, 680000)
        self.assertEqual(batch.operating_result_idr, 570000)

    def test_break_even_price_accounts_for_byproduct_revenue(self):
        batch = self.make_batch()
        self.assertEqual(batch.break_even_copra_price_idr_per_kg, 6300)

    def test_moisture_mass_balance(self):
        result = estimated_weight_at_target_moisture(100, 20, 10)
        self.assertAlmostEqual(result, 88.8888889, places=5)

    def test_invalid_moisture_rejected(self):
        with self.assertRaises(ValueError):
            estimated_weight_at_target_moisture(100, 100, 10)

    def test_zero_saleable_weight_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "BAD",
                    "saleable_copra_kg": 0,
                    "copra_price_idr_per_kg": 1,
                    "costs_idr": {},
                }
            )

    # --- acceptance / yield / moisture integration ---------------------------------

    def test_acceptance_rate_and_rejected_weight(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "ACC-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "dispatched_copra_kg": 110,
            }
        )
        self.assertAlmostEqual(batch.acceptance_rate_pct, 90.9090909, places=5)
        self.assertAlmostEqual(batch.rejected_kg, 10)
        self.assertEqual(batch.realised_price_idr_per_kg, 12000)

    def test_saleable_weight_above_dispatched_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "ACC-BAD",
                    "saleable_copra_kg": 120,
                    "copra_price_idr_per_kg": 12000,
                    "dispatched_copra_kg": 110,
                }
            )

    def test_copra_yield_from_kernel_input(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "YLD-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "kernel_input_kg": 400,
            }
        )
        self.assertAlmostEqual(batch.copra_yield_pct, 25.0)

    def test_kernel_input_must_be_positive(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "YLD-BAD",
                    "saleable_copra_kg": 100,
                    "copra_price_idr_per_kg": 12000,
                    "kernel_input_kg": 0,
                }
            )

    def test_moisture_normalised_weight_integrated(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "MOI-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "moisture_pct": 20,
                "target_moisture_pct": 10,
            }
        )
        self.assertAlmostEqual(batch.moisture_normalised_kg, 88.8888889, places=5)

    def test_moisture_requires_target(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "MOI-BAD",
                    "saleable_copra_kg": 100,
                    "copra_price_idr_per_kg": 12000,
                    "moisture_pct": 20,
                }
            )

    # --- cash collection ------------------------------------------------------------

    def test_cash_collection_days(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "CASH-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "sale_date": "2026-12-01",
                "payment_date": "2026-12-15",
            }
        )
        self.assertEqual(batch.cash_collection_days, 14)
        self.assertEqual(batch.sale_date, dt.date(2026, 12, 1))

    def test_payment_before_sale_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "CASH-BAD",
                    "saleable_copra_kg": 100,
                    "copra_price_idr_per_kg": 12000,
                    "sale_date": "2026-12-15",
                    "payment_date": "2026-12-01",
                }
            )

    def test_invalid_date_format_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "DATE-BAD",
                    "saleable_copra_kg": 100,
                    "copra_price_idr_per_kg": 12000,
                    "sale_date": "15/12/2026",
                }
            )

    # --- sensitivity ----------------------------------------------------------------

    def test_sensitivity_price_drop(self):
        batch = self.make_batch()
        results = {
            row["scenario"]: row
            for row in run_sensitivity(
                batch,
                [
                    {"name": "price -10%", "copra_price_delta_pct": -10},
                    {"name": "raw material +10%", "raw_material_delta_pct": 10},
                    {"name": "drying +10%", "drying_energy_delta_pct": 10},
                    {"name": "by-product zero", "byproduct_revenue_idr": 0},
                ],
            )
        }
        self.assertAlmostEqual(results["price -10%"]["operating_result_idr"], 450000)
        self.assertAlmostEqual(results["price -10%"]["delta_vs_base_idr"], -120000)
        self.assertAlmostEqual(results["raw material +10%"]["operating_result_idr"], 520000)
        self.assertAlmostEqual(results["drying +10%"]["operating_result_idr"], 565000)
        self.assertAlmostEqual(results["by-product zero"]["operating_result_idr"], 520000)

    def test_sensitivity_reports_break_even_and_collection_days(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "SENS-1",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "costs_idr": {"raw_material": 500000},
                "sale_date": "2026-12-01",
                "payment_date": "2026-12-15",
            }
        )
        (row,) = run_sensitivity(
            batch,
            [
                {"name": "payment +30 days", "collection_days_delta": 30},
            ],
        )
        self.assertEqual(row["cash_collection_days"], 44)
        self.assertAlmostEqual(row["break_even_copra_price_idr_per_kg"], 5000)

    def test_sensitivity_rejects_negative_saleable_weight(self):
        batch = self.make_batch()
        with self.assertRaises(ValueError):
            run_sensitivity(batch, [{"name": "wipeout", "saleable_kg_delta_pct": -100}])

    def test_default_scenarios_cover_documented_cases(self):
        batch = self.make_batch()
        names = [scenario["name"] for scenario in default_scenarios(batch)]
        joined = " | ".join(names)
        for fragment in ("raw material +5%", "copra price -5%", "drying +10%", "by-product zero"):
            self.assertIn(fragment, joined)
        rows = run_sensitivity(batch, default_scenarios(batch))
        self.assertEqual(len(rows), len(default_scenarios(batch)))
        self.assertTrue(all(row["operating_result_idr"] is not None for row in rows))

    # --- monthly aggregation --------------------------------------------------------

    def make_second_batch(self):
        return BatchInput.from_dict(
            {
                "batch_id": "TEST-2",
                "saleable_copra_kg": 50,
                "copra_price_idr_per_kg": 14000,
                "costs_idr": {"raw_material": 300000},
                "sale_date": "2026-12-10",
                "payment_date": "2026-12-20",
            }
        )

    def test_monthly_aggregation_totals(self):
        first = BatchInput.from_dict(
            {
                **{
                    "batch_id": "TEST-1",
                    "saleable_copra_kg": 100,
                    "copra_price_idr_per_kg": 12000,
                    "byproduct_revenue_idr": 50000,
                    "costs_idr": {
                        "raw_material": 500000,
                        "labour": 100000,
                        "drying_energy": 50000,
                        "overhead_allocation": 25000,
                        "finance": 5000,
                    },
                },
                "sale_date": "2026-12-01",
                "payment_date": "2027-01-10",
            }
        )
        summary = aggregate_batches([first, self.make_second_batch()])
        self.assertEqual(summary["batch_count"], 2)
        self.assertEqual(summary["total_saleable_kg"], 150)
        self.assertEqual(summary["total_revenue_idr"], 1950000)
        self.assertEqual(summary["total_cost_idr"], 980000)
        self.assertEqual(summary["operating_result_idr"], 970000)
        self.assertAlmostEqual(summary["weighted_margin_pct"], 49.7435897, places=5)
        self.assertAlmostEqual(
            summary["weighted_realised_price_idr_per_kg"], 12666.6666667, places=5
        )
        self.assertAlmostEqual(summary["weighted_cost_per_kg_idr"], 6533.3333333, places=5)
        self.assertAlmostEqual(summary["weighted_avg_collection_days"], 29.2307692, places=5)

    def test_monthly_as_of_cash_split(self):
        first = BatchInput.from_dict(
            {
                "batch_id": "A",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "byproduct_revenue_idr": 50000,
                "sale_date": "2026-12-01",
                "payment_date": "2027-01-10",
            }
        )
        second = self.make_second_batch()
        summary = aggregate_batches([first, second], as_of=dt.date(2026, 12, 31))
        self.assertEqual(summary["cash_collected_idr"], 700000)
        self.assertEqual(summary["receivables_idr"], 1250000)

    def test_aggregate_requires_batches(self):
        with self.assertRaises(ValueError):
            aggregate_batches([])

    # --- hardening (found by probing, 2026-12-28) ------------------------------------

    def test_non_finite_numbers_rejected(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                BatchInput.from_dict(
                    {
                        "batch_id": "NONFINITE",
                        "saleable_copra_kg": bad,
                        "copra_price_idr_per_kg": 1,
                    }
                )
            with self.assertRaises(ValueError):
                BatchInput.from_dict(
                    {
                        "batch_id": "NONFINITE",
                        "saleable_copra_kg": 1,
                        "copra_price_idr_per_kg": 1,
                        "costs_idr": {"raw_material": bad},
                    }
                )

    def test_unknown_cost_key_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            BatchInput.from_dict(
                {
                    "batch_id": "TYPO",
                    "saleable_copra_kg": 1,
                    "copra_price_idr_per_kg": 1,
                    "costs_idr": {"raw_matrial": 999},
                }
            )
        self.assertIn("raw_matrial", str(ctx.exception))

    def test_yield_scenario_changes_yield_in_points(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "YLD-S",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 1000,
                "kernel_input_kg": 400,
            }
        )
        (row,) = run_sensitivity(batch, [{"name": "yield -5pp", "yield_delta_pp": -5}])
        self.assertAlmostEqual(row["saleable_copra_kg"], 80.0)
        (fallback,) = run_sensitivity(batch, [{"name": "kg -5%", "saleable_kg_delta_pct": -5}])
        self.assertAlmostEqual(fallback["saleable_copra_kg"], 95.0)

    def test_yield_scenario_requires_kernel_input(self):
        with self.assertRaises(ValueError):
            run_sensitivity(self.make_batch(), [{"name": "yield -5pp", "yield_delta_pp": -5}])

    def test_default_yield_scenarios_use_points_when_kernel_known(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "YLD-D",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 1000,
                "kernel_input_kg": 400,
            }
        )
        rows = {r["scenario"]: r for r in run_sensitivity(batch, default_scenarios(batch))}
        self.assertAlmostEqual(rows["saleable yield -5pp"]["saleable_copra_kg"], 80.0)

    def test_zero_revenue_aggregation_has_no_collection_days(self):
        zero = BatchInput.from_dict(
            {
                "batch_id": "ZERO",
                "saleable_copra_kg": 1,
                "copra_price_idr_per_kg": 0,
                "sale_date": "2026-01-01",
                "payment_date": "2026-01-05",
            }
        )
        self.assertIsNone(aggregate_batches([zero])["weighted_avg_collection_days"])

    def test_duplicate_batch_ids_rejected(self):
        a = self.make_batch()
        b = BatchInput.from_dict(
            {
                "batch_id": "TEST-1",
                "saleable_copra_kg": 50,
                "copra_price_idr_per_kg": 1,
            }
        )
        with self.assertRaises(ValueError):
            aggregate_batches([a, b])

    def test_single_report_honours_as_of(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "ASOF",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 1000,
                "sale_date": "2026-12-01",
                "payment_date": "2027-01-10",
            }
        )
        report = single_report(batch, as_of=dt.date(2026, 12, 31))
        self.assertEqual(report["cash_collected_idr"], 0)
        self.assertEqual(report["receivables_idr"], 100000)
        self.assertEqual(report["as_of"], "2026-12-31")
        self.assertNotIn("as_of", single_report(batch))

    # --- engine extensions (2026-12-28) ----------------------------------------------

    def test_dry_basis_economics_price_at_target_moisture(self):
        wet = BatchInput.from_dict(
            {
                "batch_id": "WET",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "moisture_pct": 20,
                "target_moisture_pct": 10,
            }
        )
        dry = wet.dry_basis()
        self.assertAlmostEqual(dry.saleable_copra_kg, 88.8888889, places=5)
        self.assertAlmostEqual(dry.copra_price_idr_per_kg, 1200000 / (100 * 0.8 / 0.9), places=5)
        self.assertAlmostEqual(dry.copra_revenue_idr, wet.copra_revenue_idr, places=5)
        kept = wet.dry_basis(price_basis="target_moisture")
        self.assertEqual(kept.copra_price_idr_per_kg, 12000)
        self.assertEqual(dry.moisture_pct, 10)
        self.assertEqual(dry.moisture_normalised_kg, dry.saleable_copra_kg)

    def test_dry_basis_requires_moisture(self):
        with self.assertRaises(ValueError):
            self.make_batch().dry_basis()

    def test_cost_drivers_share_sums_to_100(self):
        drivers = self.make_batch().cost_drivers()
        self.assertAlmostEqual(sum(d["share_pct"] for d in drivers), 100.0)
        self.assertEqual(drivers[0]["key"], "raw_material")
        self.assertEqual(len(drivers), len(COST_KEYS))

    def test_cost_drivers_zero_cost(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "FREE",
                "saleable_copra_kg": 10,
                "copra_price_idr_per_kg": 1000,
            }
        )
        self.assertTrue(all(d["share_pct"] == 0 for d in batch.cost_drivers()))

    def test_cost_per_kg_breakdown(self):
        breakdown = self.make_batch().cost_per_kg_breakdown()
        self.assertAlmostEqual(breakdown["raw_material"], 5000)
        self.assertAlmostEqual(sum(breakdown.values()), self.make_batch().cost_per_saleable_kg_idr)

    def test_aggregate_includes_per_batch_rows(self):
        summary = aggregate_batches([self.make_batch(), self.make_second_batch()])
        self.assertEqual([row["batch_id"] for row in summary["batches"]], ["TEST-1", "TEST-2"])
        self.assertEqual(summary["batches"][0]["operating_result_idr"], 570000)
        self.assertAlmostEqual(summary["batches"][0]["margin_pct"], 45.6)

    def test_net_received_after_deductions(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "DED",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "byproduct_revenue_idr": 50000,
                "costs_idr": {"raw_material": 500000},
                "deductions_idr": 150000,
                "sale_date": "2026-12-01",
                "payment_date": "2026-12-15",
            }
        )
        self.assertEqual(batch.operating_result_idr, 750000)
        self.assertEqual(batch.net_received_idr, 600000)
        self.assertEqual(batch.report()["net_received_idr"], 600000)

    def test_negative_deductions_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict(
                {
                    "batch_id": "DED-BAD",
                    "saleable_copra_kg": 1,
                    "copra_price_idr_per_kg": 1,
                    "deductions_idr": -5,
                }
            )

    # --- third review (2026-12-28) ---------------------------------------------------

    def test_unknown_scenario_key_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            run_sensitivity(self.make_batch(), [{"name": "typo", "magic_delta": 5}])
        self.assertIn("magic_delta", str(ctx.exception))

    def test_as_of_receivable_is_net_of_deductions(self):
        batch = BatchInput.from_dict(
            {
                "batch_id": "NET-ASOF",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 1000,
                "deductions_idr": 30000,
                "sale_date": "2026-12-01",
                "payment_date": "2027-01-10",
            }
        )
        self.assertEqual(batch.net_revenue_idr, 70000)
        report = single_report(batch, as_of=dt.date(2026, 12, 31))
        self.assertEqual(report["receivables_idr"], 70000)
        summary = aggregate_batches([batch], as_of=dt.date(2026, 12, 31))
        self.assertEqual(summary["receivables_idr"], 70000)
        paid = single_report(batch, as_of=dt.date(2027, 2, 1))
        self.assertEqual(paid["cash_collected_idr"], 70000)


if __name__ == "__main__":
    unittest.main()
