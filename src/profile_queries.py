
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

query = """
EXPLAIN ANALYZE
SELECT
    activity_name,
    COUNT(*) AS total_observations,
    AVG("tBodyAcc-mean()-X") AS avg_x,
    AVG("tBodyAcc-mean()-Y") AS avg_y,
    AVG("tBodyAcc-mean()-Z") AS avg_z
FROM silver_observations
GROUP BY activity_name;
"""

print("\n========== DUCKDB QUERY PROFILE ==========\n")

result = con.execute(query).fetchall()

for row in result:
    for value in row:
        print(value)

con.close()
