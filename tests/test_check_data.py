import unittest

from scripts.check_data import validate_rows

HEADER = {
    "indicator": "Copra exports",
    "observation_period": "2024",
    "publication_date": "2026-12-28",
    "geography": "Indonesia",
    "product": "Copra",
    "value": "29739.7",
    "unit": "tonne",
    "status": "VERIFIED",
    "source_name": "WITS",
    "source_url": "https://wits.worldbank.org/",
}


class CheckDataTests(unittest.TestCase):
    def test_valid_row_passes(self):
        self.assertEqual(validate_rows("sector_indicators.csv", [dict(HEADER)]), [])

    def test_missing_source_rejected(self):
        row = dict(HEADER, source_url="")
        problems = validate_rows("sector_indicators.csv", [row])
        self.assertTrue(any("source_url" in p for p in problems))

    def test_non_numeric_value_rejected(self):
        row = dict(HEADER, value="about 30k")
        problems = validate_rows("sector_indicators.csv", [row])
        self.assertTrue(any("not numeric" in p for p in problems))

    def test_unknown_status_rejected(self):
        row = dict(HEADER, status="MAYBE")
        problems = validate_rows("sector_indicators.csv", [row])
        self.assertTrue(any("unknown status" in p for p in problems))

    def test_bad_date_rejected(self):
        row = dict(HEADER, publication_date="28/12/2026")
        problems = validate_rows("sector_indicators.csv", [row])
        self.assertTrue(any("ISO date" in p for p in problems))

    def test_duplicate_row_rejected(self):
        problems = validate_rows("sector_indicators.csv", [dict(HEADER), dict(HEADER)])
        self.assertTrue(any("duplicate" in p for p in problems))

    def test_empty_file_rejected(self):
        self.assertTrue(validate_rows("sector_indicators.csv", []))


if __name__ == "__main__":
    unittest.main()
