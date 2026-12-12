"""Bulk-load generated CSVs into employee_staging_v2 using parameterized inserts."""

import csv
import sys
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG, GENERATED_DIR

FILES = {
    "stg_raw_ibm_hr": "stg_raw_ibm_hr.csv",
    "stg_employee_baseline": "stg_employee_baseline.csv",
    "stg_employees": "stg_employees.csv",
    "stg_historical_changes": "stg_historical_changes.csv",
    "stg_departments": "stg_departments.csv",
    "stg_projects": "stg_projects.csv",
    "stg_project_assignments": "stg_project_assignments.csv",
    "stg_reviews": "stg_reviews.csv",
}


def load_table(cursor, table, file_path):
    if not file_path.is_file():
        raise FileNotFoundError(file_path)
    with file_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames
        if not cols:
            raise ValueError(f"CSV header missing: {file_path}")
        sql = (
            f"INSERT INTO `{table}` "
            f"({', '.join(f'`{c}`' for c in cols)}) "
            f"VALUES ({', '.join(['%s'] * len(cols))})"
        )
        batch, total = [], 0
        for row in reader:
            batch.append(tuple(v if v not in ("", None) else None for v in row.values()))
            if len(batch) == 1000:
                cursor.executemany(sql, batch)
                total += len(batch)
                batch.clear()
        if batch:
            cursor.executemany(sql, batch)
            total += len(batch)
    return total


def main():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG, database="employee_staging_v2")
        cur = conn.cursor()

        # This replaces the current staging batch only; no schemas are dropped.
        for table in [
            "stg_reviews", "stg_project_assignments", "stg_historical_changes",
            "stg_employees", "stg_employee_baseline", "stg_projects",
            "stg_departments", "stg_raw_ibm_hr"
        ]:
            cur.execute(f"DELETE FROM `{table}`")
        cur.execute("""
            INSERT INTO stg_batches(batch_id, source_system, started_at, status)
            VALUES (1, 'IBM_HR_AND_SYNTHETIC', NOW(), 'LOADING')
            ON DUPLICATE KEY UPDATE
              source_system=VALUES(source_system),
              started_at=NOW(), finished_at=NULL, status='LOADING'
        """)
        conn.commit()

        for table, filename in FILES.items():
            count = load_table(cur, table, GENERATED_DIR / filename)
            conn.commit()
            print(f"{table}: {count:,} rows loaded")

        cur.execute("""
            UPDATE stg_batches
            SET status='COMPLETED', finished_at=NOW()
            WHERE batch_id=1
        """)
        conn.commit()
        print("Staging load completed.")
    except (Error, OSError, ValueError) as exc:
        if conn:
            conn.rollback()
        print(f"Staging load failed: {exc}", file=sys.stderr)
        raise
    finally:
        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    main()
