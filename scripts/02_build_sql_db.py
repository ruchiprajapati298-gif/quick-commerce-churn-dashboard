"""
02_build_sql_db.py
------------------
Creates SQLite star-schema warehouse (data/processed/qcomm_churn.db),
runs all 8 analytical SQL queries (cohorts, RFM, payment, SLA, city tier),
and saves CSV extracts + formatted SQL report.
"""

from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "outputs"
PROC_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = PROC_DIR / "qcomm_churn.db"


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            if pd.isna(v):
                vals.append("—")
            elif isinstance(v, float):
                vals.append(f"{v:,.2f}")
            elif isinstance(v, int):
                vals.append(f"{v:,}")
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main():
    print(f"Building SQLite database -> {DB_PATH}")
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))

    for tbl in ["dim_customer", "dim_product", "fact_orders", "fact_campaigns"]:
        df = pd.read_csv(RAW_DIR / f"{tbl}.csv")
        df.to_sql(tbl, conn, if_exists="append", index=False)
        print(f"  Loaded {tbl:<16} -> {len(df):>6,} rows")
    conn.commit()

    # Parse & execute queries from cohort_and_rfm.sql
    sql_text = (SQL_DIR / "cohort_and_rfm.sql").read_text(encoding="utf-8")
    blocks, cur_title, cur_sql = [], None, []
    for line in sql_text.splitlines():
        if line.startswith("-- Q"):
            if cur_title and cur_sql:
                blocks.append((cur_title, "\n".join(cur_sql).strip()))
            cur_title, cur_sql = line[3:].strip(), []
        elif cur_title is not None:
            cur_sql.append(line)
    if cur_title and cur_sql:
        blocks.append((cur_title, "\n".join(cur_sql).strip()))

    md = ["# SQL Cohort, RFM & Retention Query Results", ""]
    for idx, (title, q) in enumerate(blocks, start=1):
        res = pd.read_sql_query(q, conn)
        md.append(f"## {title}\n")
        md.append(df_to_md(res))
        md.append("")
        if idx == 1:
            res.to_csv(PROC_DIR / "cohort_retention.csv", index=False)
        elif idx == 2:
            res.to_csv(PROC_DIR / "rfm_segments.csv", index=False)

    (OUT_DIR / "sql_query_results.md").write_text("\n".join(md), encoding="utf-8")
    conn.close()
    print(f"  Executed {len(blocks)} SQL queries -> outputs/sql_query_results.md")


if __name__ == "__main__":
    main()
