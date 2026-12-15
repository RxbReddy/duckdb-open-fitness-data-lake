
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "fitness.duckdb"


def test_silver_observation_count():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    count = con.execute("""
        SELECT COUNT(*)
        FROM silver_observations
    """).fetchone()[0]

    con.close()

    assert count == 10299


def test_activity_categories():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    count = con.execute("""
        SELECT COUNT(DISTINCT activity_name)
        FROM silver_observations
    """).fetchone()[0]

    con.close()

    assert count == 6


def test_no_missing_activity_labels():
    con = duckdb.connect(str(DB_PATH), read_only=True)

    count = con.execute("""
        SELECT COUNT(*)
        FROM silver_observations
        WHERE activity_name IS NULL
    """).fetchone()[0]

    con.close()

    assert count == 0
