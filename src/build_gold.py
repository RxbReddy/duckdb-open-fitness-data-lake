
from pathlib import Path
import duckdb

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH))

print("\n========== GOLD LAYER BUILD STARTED ==========\n")

# --------------------------------------------------
# 2. ACTIVITY SUMMARY
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE gold_activity_summary AS
    SELECT
        dataset_split,
        activity_id,
        activity_name,
        COUNT(*) AS total_observations,
        COUNT(DISTINCT subject_id) AS total_participants,
        ROUND(AVG("tBodyAcc-mean()-X"), 5) AS avg_body_acc_x,
        ROUND(AVG("tBodyAcc-mean()-Y"), 5) AS avg_body_acc_y,
        ROUND(AVG("tBodyAcc-mean()-Z"), 5) AS avg_body_acc_z
    FROM silver_observations
    GROUP BY
        dataset_split,
        activity_id,
        activity_name
""")

print("Created gold_activity_summary.")

# --------------------------------------------------
# 3. PARTICIPANT ACTIVITY SUMMARY
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE gold_subject_activity AS
    SELECT
        subject_id,
        activity_name,
        COUNT(*) AS total_observations,
        ROUND(AVG("tBodyAcc-mean()-X"), 5) AS avg_body_acc_x,
        ROUND(AVG("tBodyAcc-mean()-Y"), 5) AS avg_body_acc_y,
        ROUND(AVG("tBodyAcc-mean()-Z"), 5) AS avg_body_acc_z
    FROM silver_observations
    GROUP BY
        subject_id,
        activity_name
""")

print("Created gold_subject_activity.")

# --------------------------------------------------
# 4. SENSOR SUMMARY BY ACTIVITY
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE gold_sensor_summary AS
    SELECT
        activity_name,
        COUNT(*) AS total_observations,

        ROUND(AVG("tBodyAcc-mean()-X"), 5)
            AS avg_body_acc_x,

        ROUND(STDDEV("tBodyAcc-mean()-X"), 5)
            AS stddev_body_acc_x,

        ROUND(AVG("tBodyAcc-mean()-Y"), 5)
            AS avg_body_acc_y,

        ROUND(STDDEV("tBodyAcc-mean()-Y"), 5)
            AS stddev_body_acc_y,

        ROUND(AVG("tBodyAcc-mean()-Z"), 5)
            AS avg_body_acc_z,

        ROUND(STDDEV("tBodyAcc-mean()-Z"), 5)
            AS stddev_body_acc_z

    FROM silver_observations
    GROUP BY activity_name
""")

print("Created gold_sensor_summary.")

# --------------------------------------------------
# 5. VALIDATE GOLD TABLES
# --------------------------------------------------

print("\nGold table validation:")

gold_tables = [
    "gold_activity_summary",
    "gold_subject_activity",
    "gold_sensor_summary"
]

for table in gold_tables:
    count = con.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,} rows")

# --------------------------------------------------
# 6. DISPLAY SAMPLE RESULTS
# --------------------------------------------------

print("\nActivity summary:")

rows = con.execute("""
    SELECT *
    FROM gold_activity_summary
    ORDER BY dataset_split, activity_name
""").fetchall()

for row in rows:
    print(row)

print("\n========== GOLD LAYER BUILD COMPLETE ==========\n")

con.close()
