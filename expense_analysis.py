"""
Week 1 Task 01: Expense Data Cleaning & Exploratory Analysis

Run:
    python expense_analysis.py

The script reads expenses.csv from this folder and creates:
    clean.csv
    category_totals.csv
    category_expenses.png
    cleaning_summary.txt
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "expenses.csv"

REQUIRED_COLUMNS = ["transaction_id", "date", "category", "description", "amount"]
ESSENTIAL_COLUMNS = ["transaction_id", "date", "category", "amount"]


def clean_expenses(data):
    """Return a cleaned DataFrame and a dictionary describing cleaning actions."""
    data = data.copy()
    report = {
        "input_rows": int(len(data)),
        "missing_values_before": int(data.isna().sum().sum()),
        "duplicate_transaction_ids_removed": 0,
        "rows_removed_for_missing_essential_fields": 0,
        "rows_removed_for_invalid_date_or_amount": 0,
        "missing_descriptions_filled": 0,
    }

    # Standardise column names and text fields.
    data.columns = [str(column).strip().lower() for column in data.columns]
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        raise ValueError("Missing required columns: " + ", ".join(missing_columns))

    for column in ["transaction_id", "date", "category", "description"]:
        data[column] = data[column].replace(r"^\s*$", np.nan, regex=True)
        data[column] = data[column].apply(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    # Convert date and amount into consistent data types.
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce")

    # A transaction ID identifies a transaction. Keep the first copy of a repeated ID.
    before = len(data)
    data = data.drop_duplicates(subset=["transaction_id"], keep="first")
    report["duplicate_transaction_ids_removed"] = int(before - len(data))

    # Do not invent missing IDs, dates, categories, or amounts. Remove those incomplete rows.
    before = len(data)
    data = data.dropna(subset=ESSENTIAL_COLUMNS)
    report["rows_removed_for_missing_essential_fields"] = int(before - len(data))

    # Reject zero/negative expenses because this sample task models expense outflows.
    # In a real financial dataset, refunds/credits would need a separate documented rule.
    before = len(data)
    data = data[data["amount"] > 0]
    report["rows_removed_for_invalid_date_or_amount"] = int(before - len(data))

    # Description is optional, so preserve the transaction and label the missing description.
    report["missing_descriptions_filled"] = int(data["description"].isna().sum())
    data["description"] = data["description"].fillna("Unspecified")

    data["amount"] = data["amount"].round(2)
    data = data.sort_values(["date", "transaction_id"]).reset_index(drop=True)

    report["output_rows"] = int(len(data))
    report["missing_values_after"] = int(data.isna().sum().sum())
    return data, report


def create_outputs(cleaned, report):
    """Save cleaned data, category totals, chart, and a plain-text summary."""
    clean_path = BASE_DIR / "clean.csv"
    totals_path = BASE_DIR / "category_totals.csv"
    chart_path = BASE_DIR / "category_expenses.png"
    summary_path = BASE_DIR / "cleaning_summary.txt"

    cleaned.to_csv(clean_path, index=False, date_format="%Y-%m-%d")

    totals = (
        cleaned.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
    totals["amount"] = totals["amount"].round(2)
    totals.to_csv(totals_path, index=False)

    plt.figure(figsize=(9, 5))
    bars = plt.bar(totals["category"], totals["amount"])
    plt.title("Total Expenses by Category")
    plt.xlabel("Expense Category")
    plt.ylabel("Total Amount")
    plt.xticks(rotation=25, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, value in zip(bars, totals["amount"]):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:,.2f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    plt.tight_layout()
    plt.savefig(chart_path, dpi=150)
    plt.close()

    lines = [
        "WEEK 1 EXPENSE DATA CLEANING SUMMARY",
        "====================================",
        f"Input rows: {report['input_rows']}",
        f"Missing cells before cleaning: {report['missing_values_before']}",
        f"Repeated transaction IDs removed: {report['duplicate_transaction_ids_removed']}",
        f"Rows removed for missing essential fields: {report['rows_removed_for_missing_essential_fields']}",
        f"Rows removed for invalid date or non-positive amount: {report['rows_removed_for_invalid_date_or_amount']}",
        f"Missing descriptions filled as 'Unspecified': {report['missing_descriptions_filled']}",
        f"Output rows: {report['output_rows']}",
        f"Missing cells after cleaning: {report['missing_values_after']}",
        "",
        "Cleaning policy:",
        "- Transaction ID is the unique transaction key; keep the first occurrence.",
        "- Rows missing transaction ID, date, category, or amount are excluded.",
        "- Invalid dates and non-positive amounts are excluded.",
        "- Missing optional descriptions are filled with 'Unspecified'.",
        "- Identical amounts with different transaction IDs are retained.",
        "",
        "Category totals:",
        *[f"- {category}: {amount:.2f}" for category, amount in
          cleaned.groupby("category")["amount"].sum().sort_values(ascending=False).items()],
    ]
    summary_path.write_text("\n".join(lines), encoding="utf-8")
    return totals


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "expenses.csv was not found. Put it in the same folder as expense_analysis.py."
        )
    original = pd.read_csv(INPUT_FILE)
    cleaned, report = clean_expenses(original)
    totals = create_outputs(cleaned, report)

    print("Cleaning and analysis completed successfully.")
    print(f"Original records: {report['input_rows']}")
    print(f"Cleaned records: {report['output_rows']}")
    print("\nCategory-wise totals:")
    print(totals.to_string(index=False))
    print("\nCreated: clean.csv, category_totals.csv, category_expenses.png, cleaning_summary.txt")


if __name__ == "__main__":
    main()
