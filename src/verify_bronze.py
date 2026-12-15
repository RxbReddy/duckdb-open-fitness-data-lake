from pathlib import Path
import duckdb

# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

print("\n========== BRONZE VALIDATION ==========\n")

# --------------------------------------------------
# 2. LIST ALL TABLES
# --------------------------------------------------

tables = con.execute("SHOW TABLES").fetchall()

print("Tables found in DuckDB:")

for table in tables:
    print(f" - {table[0]}")

# --------------------------------------------------
# 3. CHECK ROW COUNTS
# --------------------------------------------------

print("\nRow counts:")

for (table_name,) in tables:
    count = con.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    print(f"{table_name}: {count:,} rows")

# --------------------------------------------------
# 4. CHECK METADATA COUNTS
# --------------------------------------------------

print("\nMetadata validation:")

for table_name in ["bronze_features", "bronze_activities"]:
    count = con.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    print(f"{table_name}: {count:,} records")

print("\n========== VALIDATION COMPLETE ==========\n")

con.close()