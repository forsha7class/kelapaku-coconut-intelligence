import datetime as dt
import unittest

from models.copra_unit_economics import (
    BatchInput,
    aggregate_batches,
    default_scenarios,
    estimated_weight_at_target_moisture,
    run_sensitivity,
)


class CopraUnitEconomicsTests(unittest.TestCase):
    def make_batch(self):
        return BatchInput.from_dict({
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
        })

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
            BatchInput.from_dict({
                "batch_id": "BAD",
                "saleable_copra_kg": 0,
                "copra_price_idr_per_kg": 1,
                "costs_idr": {},
            })

    # --- acceptance / yield / moisture integration ---------------------------------

    def test_acceptance_rate_and_rejected_weight(self):
        batch = BatchInput.from_dict({
            "batch_id": "ACC-1",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "dispatched_copra_kg": 110,
        })
        self.assertAlmostEqual(batch.acceptance_rate_pct, 90.9090909, places=5)
        self.assertAlmostEqual(batch.rejected_kg, 10)
        self.assertEqual(batch.realised_price_idr_per_kg, 12000)

    def test_saleable_weight_above_dispatched_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict({
                "batch_id": "ACC-BAD",
                "saleable_copra_kg": 120,
                "copra_price_idr_per_kg": 12000,
                "dispatched_copra_kg": 110,
            })

    def test_copra_yield_from_kernel_input(self):
        batch = BatchInput.from_dict({
            "batch_id": "YLD-1",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "kernel_input_kg": 400,
        })
        self.assertAlmostEqual(batch.copra_yield_pct, 25.0)

    def test_kernel_input_must_be_positive(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict({
                "batch_id": "YLD-BAD",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "kernel_input_kg": 0,
            })

    def test_moisture_normalised_weight_integrated(self):
        batch = BatchInput.from_dict({
            "batch_id": "MOI-1",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "moisture_pct": 20,
            "target_moisture_pct": 10,
        })
        self.assertAlmostEqual(batch.moisture_normalised_kg, 88.8888889, places=5)

    def test_moisture_requires_target(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict({
                "batch_id": "MOI-BAD",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "moisture_pct": 20,
            })

    # --- cash collection ------------------------------------------------------------

    def test_cash_collection_days(self):
        batch = BatchInput.from_dict({
            "batch_id": "CASH-1",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "sale_date": "2026-12-01",
            "payment_date": "2026-12-15",
        })
        self.assertEqual(batch.cash_collection_days, 14)
        self.assertEqual(batch.sale_date, dt.date(2026, 12, 1))

    def test_payment_before_sale_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict({
                "batch_id": "CASH-BAD",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "sale_date": "2026-12-15",
                "payment_date": "2026-12-01",
            })

    def test_invalid_date_format_rejected(self):
        with self.assertRaises(ValueError):
            BatchInput.from_dict({
                "batch_id": "DATE-BAD",
                "saleable_copra_kg": 100,
                "copra_price_idr_per_kg": 12000,
                "sale_date": "15/12/2026",
            })

    # --- sensitivity ----------------------------------------------------------------

    def test_sensitivity_price_drop(self):
        batch = self.make_batch()
        results = {row["scenario"]: row for row in run_sensitivity(batch, [
            {"name": "price -10%", "copra_price_delta_pct": -10},
            {"name": "raw material +10%", "raw_material_delta_pct": 10},
            {"name": "drying +10%", "drying_energy_delta_pct": 10},
            {"name": "by-product zero", "byproduct_revenue_idr": 0},
        ])}
        self.assertAlmostEqual(results["price -10%"]["operating_result_idr"], 450000)
        self.assertAlmostEqual(results["price -10%"]["delta_vs_base_idr"], -120000)
        self.assertAlmostEqual(results["raw material +10%"]["operating_result_idr"], 520000)
        self.assertAlmostEqual(results["drying +10%"]["operating_result_idr"], 565000)
        self.assertAlmostEqual(results["by-product zero"]["operating_result_idr"], 520000)

    def test_sensitivity_reports_break_even_and_collection_days(self):
        batch = BatchInput.from_dict({
            "batch_id": "SENS-1",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "costs_idr": {"raw_material": 500000},
            "sale_date": "2026-12-01",
            "payment_date": "2026-12-15",
        })
        (row,) = run_sensitivity(batch, [
            {"name": "payment +30 days", "collection_days_delta": 30},
        ])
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
        return BatchInput.from_dict({
            "batch_id": "TEST-2",
            "saleable_copra_kg": 50,
            "copra_price_idr_per_kg": 14000,
            "costs_idr": {"raw_material": 300000},
            "sale_date": "2026-12-10",
            "payment_date": "2026-12-20",
        })

    def test_monthly_aggregation_totals(self):
        first = BatchInput.from_dict({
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
        })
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
        first = BatchInput.from_dict({
            "batch_id": "A",
            "saleable_copra_kg": 100,
            "copra_price_idr_per_kg": 12000,
            "byproduct_revenue_idr": 50000,
            "sale_date": "2026-12-01",
            "payment_date": "2027-01-10",
        })
        second = self.make_second_batch()
        summary = aggregate_batches([first, second], as_of=dt.date(2026, 12, 31))
        self.assertEqual(summary["cash_collected_idr"], 700000)
        self.assertEqual(summary["receivables_idr"], 1250000)

    def test_aggregate_requires_batches(self):
        with self.assertRaises(ValueError):
            aggregate_batches([])


if __name__ == "__main__":
    unittest.main()
