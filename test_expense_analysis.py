"""Basic normal and boundary tests for the Week 1 cleaning function."""
import unittest
import pandas as pd
from expense_analysis import clean_expenses


class ExpenseCleaningTests(unittest.TestCase):
    def test_normal_case_removes_repeated_id_and_keeps_same_amount(self):
        sample = pd.DataFrame([
            ["A1", "2026-01-01", "Food", "Lunch", 100],
            ["A2", "2026-01-02", "Travel", "Bus", 100],
            ["A1", "2026-01-01", "Food", "Lunch", 100],
        ], columns=["transaction_id", "date", "category", "description", "amount"])
        cleaned, report = clean_expenses(sample)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(report["duplicate_transaction_ids_removed"], 1)
        self.assertEqual(cleaned["amount"].tolist(), [100, 100])

    def test_boundary_case_missing_optional_description_is_filled(self):
        sample = pd.DataFrame([
            ["B1", "2026-01-01", "Food", None, 50],
        ], columns=["transaction_id", "date", "category", "description", "amount"])
        cleaned, report = clean_expenses(sample)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.iloc[0]["description"], "Unspecified")
        self.assertEqual(report["missing_descriptions_filled"], 1)

    def test_boundary_case_missing_essential_amount_is_removed(self):
        sample = pd.DataFrame([
            ["C1", "2026-01-01", "Food", "Lunch", None],
        ], columns=["transaction_id", "date", "category", "description", "amount"])
        cleaned, report = clean_expenses(sample)
        self.assertEqual(len(cleaned), 0)
        self.assertEqual(report["rows_removed_for_missing_essential_fields"], 1)

    def test_boundary_case_empty_dataset(self):
        sample = pd.DataFrame(columns=[
            "transaction_id", "date", "category", "description", "amount"
        ])
        cleaned, report = clean_expenses(sample)
        self.assertEqual(len(cleaned), 0)
        self.assertEqual(report["output_rows"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
