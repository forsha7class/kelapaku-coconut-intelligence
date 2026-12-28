import unittest

from models.copra_unit_economics import BatchInput, estimated_weight_at_target_moisture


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


if __name__ == "__main__":
    unittest.main()
