"""
Day 2 - Run Analytical Queries
Runs all 10 queries in sql/queries.sql against data/db/bluestock_mf.db and
prints the results. No sqlite3 CLI install needed - uses Python's built-in
sqlite3 module.

Usage:
    python run_queries.py
"""

import os
import re
import sqlite3
import pandas as pd

DB_PATH = os.path.join("data", "db", "bluestock_mf.db")
QUERIES_PATH = os.path.join("sql", "queries.sql")
OUTPUT_PATH = os.path.join("reports", "day2_query_results.md")


def main():
    if not os.path.exists(DB_PATH):
        print(f"'{DB_PATH}' not found. Run load_to_sqlite.py first.")
        return

    with open(QUERIES_PATH) as f:
        content = f.read()

    # Split on the "-- N. <description>" comment headers
    blocks = re.split(r'\n-- (\d+)\.\s*(.+)', content)
    # blocks[0] is the file header comment; then triples of (number, title, sql)
    triples = list(zip(blocks[1::3], blocks[2::3], blocks[3::3]))

    conn = sqlite3.connect(DB_PATH)
    report_lines = ["# Day 2 - Query Results\n"]

    for num, title, sql in triples:
        sql = sql.strip().rstrip(";")
        print("=" * 80)
        print(f"QUERY {num}: {title}")
        print("=" * 80)
        try:
            df = pd.read_sql_query(sql, conn)
            print(df.to_string(index=False))
            report_lines.append(f"## Query {num}: {title}\n")
            report_lines.append("```")
            report_lines.append(df.to_string(index=False))
            report_lines.append("```")
            report_lines.append("\n")
        except Exception as e:
            print(f"ERROR: {e}")
            report_lines.append(f"## Query {num}: {title}\n\nERROR: {e}\n")
        print()

    conn.close()

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"Results written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
