
from pathlib import Path
import duckdb

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH))

print("\n========== SILVER TRANSFORMATION STARTED ==========\n")

# --------------------------------------------------
# 2. COMBINE TRAIN AND TEST
# --------------------------------------------------

con.execute("""
    CREATE OR REPLACE TABLE silver_observations AS

    SELECT
        t.*,
        a.activity_name
    FROM bronze_train t
    INNER JOIN bronze_activities a
        ON t.activity_id = a.activity_id

    UNION ALL

    SELECT
        t.*,
        a.activity_name
    FROM bronze_test t
    INNER JOIN bronze_activities a
        ON t.activity_id = a.activity_id
""")

print("Created silver_observations.")

# --------------------------------------------------
# 3. VALIDATE TOTAL ROWS
# --------------------------------------------------

total_rows = con.execute("""
    SELECT COUNT(*)
    FROM silver_observations
""").fetchone()[0]

print(f"Total observations: {total_rows:,}")

# --------------------------------------------------
# 4. ACTIVITY DISTRIBUTION
# --------------------------------------------------

print("\nActivity distribution:")

activity_counts = con.execute("""
    SELECT
        activity_name,
        COUNT(*) AS observations
    FROM silver_observations
    GROUP BY activity_name
    ORDER BY observations DESC
""").fetchall()

for activity, count in activity_counts:
    print(f"{activity}: {count:,}")

# --------------------------------------------------
# 5. TRAIN VS TEST DISTRIBUTION
# --------------------------------------------------

print("\nDataset split distribution:")

split_counts = con.execute("""
    SELECT
        dataset_split,
        COUNT(*) AS observations
    FROM silver_observations
    GROUP BY dataset_split
    ORDER BY dataset_split
""").fetchall()

for split, count in split_counts:
    print(f"{split}: {count:,}")

# --------------------------------------------------
# 6. CHECK FOR MISSING ACTIVITY LABELS
# --------------------------------------------------

missing_labels = con.execute("""
    SELECT COUNT(*)
    FROM silver_observations
    WHERE activity_name IS NULL
""").fetchone()[0]

print(f"\nMissing activity labels: {missing_labels}")

# --------------------------------------------------
# 7. SAMPLE RECORDS
# --------------------------------------------------

print("\nSample observations:")

sample = con.execute("""
    SELECT
        observation_id,
        subject_id,
        activity_id,
        activity_name,
        dataset_split
    FROM silver_observations
    LIMIT 5
""").df()

print(sample)

print("\n========== SILVER TRANSFORMATION COMPLETE ==========\n")

con.close()
