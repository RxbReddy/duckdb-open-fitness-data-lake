
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"
SQL_PATH = ROOT / "sql" / "01_explore_silver.sql"

con = duckdb.connect(str(DB_PATH), read_only=True)

sql_content = SQL_PATH.read_text()

# Execute each SQL statement separately
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

for index, query in enumerate(queries, start=1):
    print(f"\n========== QUERY {index} ==========\n")

    result = con.execute(query)

    print(result.df().to_string(index=False))

con.close()
