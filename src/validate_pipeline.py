
from pathlib import Path
import duckdb
import sys

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

print("\n========== PIPELINE DATA QUALITY CHECKS ==========\n")

checks = []

def run_check(name, actual, expected):
    passed = actual == expected
    checks.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")
    print(f"       Expected: {expected}")
    print(f"       Actual:   {actual}\n")


# 1. Total observations
total = con.execute("""
    SELECT COUNT(*) FROM silver_observations
""").fetchone()[0]

run_check("Total observations", total, 10299)


# 2. Unique participants
participants = con.execute("""
    SELECT COUNT(DISTINCT subject_id)
    FROM silver_observations
""").fetchone()[0]

run_check("Unique participants", participants, 30)


# 3. Unique activities
activities = con.execute("""
    SELECT COUNT(DISTINCT activity_id)
    FROM silver_observations
""").fetchone()[0]

run_check("Activity categories", activities, 6)


# 4. Missing activity labels
missing_labels = con.execute("""
    SELECT COUNT(*)
    FROM silver_observations
    WHERE activity_name IS NULL
""").fetchone()[0]

run_check("Missing activity labels", missing_labels, 0)


# 5. Duplicate observation IDs within each split
duplicates = con.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT dataset_split, observation_id
        FROM silver_observations
        GROUP BY dataset_split, observation_id
        HAVING COUNT(*) > 1
    ) duplicate_records
""").fetchone()[0]

run_check("Duplicate observation IDs", duplicates, 0)


# 6. Gold activity summary reconciliation
gold_activity_total = con.execute("""
    SELECT SUM(total_observations)
    FROM gold_activity_summary
""").fetchone()[0]

run_check("Gold activity summary reconciliation",
          gold_activity_total, total)


# 7. Gold participant summary reconciliation
gold_subject_total = con.execute("""
    SELECT SUM(total_observations)
    FROM gold_subject_activity
""").fetchone()[0]

run_check("Gold participant summary reconciliation",
          gold_subject_total, total)


# 8. Gold sensor summary reconciliation
gold_sensor_total = con.execute("""
    SELECT SUM(total_observations)
    FROM gold_sensor_summary
""").fetchone()[0]

run_check("Gold sensor summary reconciliation",
          gold_sensor_total, total)


con.close()

passed_count = sum(checks)
failed_count = len(checks) - passed_count

print("========== FINAL RESULTS ==========")
print(f"Passed: {passed_count}")
print(f"Failed: {failed_count}")

if failed_count:
    print("\nPipeline validation FAILED.")
    sys.exit(1)

print("\nAll pipeline data quality checks PASSED.")
