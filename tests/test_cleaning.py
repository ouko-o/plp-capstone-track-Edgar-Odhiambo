import unittest

import pandas as pd

from src.cleaning import clean_transactions


class CleanTransactionsTests(unittest.TestCase):
    def test_removes_duplicates_and_invalid_rows_but_preserves_returns(self):
        sale = {
            "InvoiceNo": "100001",
            "StockCode": "A1",
            "Description": " Item ",
            "Quantity": 2,
            "InvoiceDate": "01/01/2020 10:00",
            "UnitPrice": 5.0,
            "CustomerID": 12345,
            "Country": " UK ",
        }
        raw = pd.DataFrame(
            [
                sale,
                sale.copy(),
                {**sale, "InvoiceNo": "100002", "Quantity": -1},
                {**sale, "InvoiceNo": "C100003", "Quantity": -2},
                {**sale, "InvoiceNo": "100004", "Quantity": 0},
            ]
        )

        clean, log = clean_transactions(raw)

        self.assertNotIn("CustomerID", clean.columns)
        self.assertEqual(len(clean), 3)
        self.assertEqual(set(clean["InvoiceNo"]), {"100001", "100002", "C100003"})
        self.assertEqual(clean.loc[clean["InvoiceNo"] == "100002", "is_return"].iloc[0], True)
        self.assertEqual(clean.loc[clean["InvoiceNo"] == "C100003", "is_cancelled"].iloc[0], True)
        self.assertEqual(log.loc[log["step"] == "remove_exact_duplicates", "rows_removed"].iloc[0], 1)
        self.assertEqual(log.loc[log["step"] == "remove_invalid_values", "rows_removed"].iloc[0], 1)

    def test_requires_the_expected_source_schema(self):
        with self.assertRaisesRegex(ValueError, "Missing expected source columns"):
            clean_transactions(pd.DataFrame({"InvoiceNo": ["100001"]}))


if __name__ == "__main__":
    unittest.main()
