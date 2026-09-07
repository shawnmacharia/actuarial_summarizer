import sqlite3
from pathlib import Path

from pdf_extractor.config import settings


DB_PATH = Path(settings.output_dir) / "gold_metrics.db"


def main() -> None:
    if not DB_PATH.exists():
        print(f"Database file not found: {DB_PATH}")
        print("Run 'py tests/test_run.py' first to create the Gold layer.")
        return

    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute(
            "SELECT company_name, reporting_year, revenue, net_income "
            "FROM financial_metrics"
        ).fetchall()

    print("\n--- GOLD LAYER: FINANCIAL METRICS TABLE ---")
    for company_name, reporting_year, revenue, net_income in rows:
        print(
            f"Company: {company_name} | Year: {reporting_year} | "
            f"Revenue: ${revenue}M | Net Income: ${net_income}M"
        )


if __name__ == "__main__":
    main()
