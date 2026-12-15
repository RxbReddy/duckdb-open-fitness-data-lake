
import csv
from pathlib import Path
import duckdb
from collections import Counter

# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "data" / "raw" / "UCI HAR Dataset"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

DB_PATH = PROCESSED / "fitness.duckdb"

con = duckdb.connect(str(DB_PATH))

print("\n========== BRONZE INGESTION STARTED ==========\n")


# --------------------------------------------------
# 2. LOAD FEATURE METADATA
# --------------------------------------------------

print("[1/4] Loading feature metadata...")

features = []

with open(DATASET / "features.txt", "r") as file:
    for line in file:
        parts = line.split(maxsplit=1)
        features.append(parts[1].strip())

# Generate unique DuckDB column names while preserving all 561 features

seen = {}
unique_feature_names = []

for name in features:
    seen[name] = seen.get(name, 0) + 1

    if seen[name] == 1:
        unique_name = name
    else:
        unique_name = f"{name}__dup{seen[name]}"

    unique_feature_names.append(unique_name)

column_definitions = ", ".join(
    f"'{name}': 'DOUBLE'"
    for name in unique_feature_names
)

print(f"Original feature definitions: {len(features)}")
print(f"Unique DuckDB column names: {len(unique_feature_names)}")

con.execute(f"""
    CREATE OR REPLACE TABLE bronze_features AS
    SELECT *
    FROM read_csv(
        '{(DATASET / "features.txt").as_posix()}',
        delim=' ',
        header=false,
        columns={{
            'feature_id': 'INTEGER',
            'feature_name': 'VARCHAR'
        }}
    )
""")

print(f"Loaded {len(features)} feature definitions.")

feature_counts = Counter(features)

duplicates = {
    name: count
    for name, count in feature_counts.items()
    if count > 1
}

print("\nDuplicate feature names:")
for name, count in duplicates.items():
    print(f"{name}: appears {count} times")

print(f"\nTotal feature definitions: {len(features)}")
print(f"Unique feature names: {len(feature_counts)}")
print(f"Duplicate feature names: {len(duplicates)}")
# --------------------------------------------------
# 3. LOAD ACTIVITY METADATA
# --------------------------------------------------

print("\n[2/4] Loading activity metadata...")

con.execute(f"""
    CREATE OR REPLACE TABLE bronze_activities AS
    SELECT *
    FROM read_csv(
        '{(DATASET / "activity_labels.txt").as_posix()}',
        delim=' ',
        header=false,
        columns={{
            'activity_id': 'INTEGER',
            'activity_name': 'VARCHAR'
        }}
    )
""")

activity_count = con.execute(
    "SELECT COUNT(*) FROM bronze_activities"
).fetchone()[0]

print(f"Loaded {activity_count} activity definitions.")

# --------------------------------------------------
# WHITESPACE NORMALIZATION
# --------------------------------------------------

STAGING = PROCESSED / "staging"
STAGING.mkdir(parents=True, exist_ok=True)


def normalize_whitespace_file(source_path, target_path, expected_columns):
    """
    Convert whitespace-delimited source data into TSV.
    Validate the number of fields in every row.
    """

    with open(source_path, "r") as source, \
         open(target_path, "w", newline="") as target:

        writer = csv.writer(target, delimiter="\t")

        for line_number, line in enumerate(source, start=1):

            values = line.split()

            if not values:
                continue

            if len(values) != expected_columns:
                raise ValueError(
                    f"Unexpected column count in {source_path}, "
                    f"line {line_number}: "
                    f"expected {expected_columns}, got {len(values)}"
                )

            writer.writerow(values)

    print(f"Normalized: {source_path.name}")


# --------------------------------------------------
# 4. INGEST TRAIN AND TEST DATA
# --------------------------------------------------

def ingest_split(split):

    print(f"\nProcessing {split.upper()} data...")

    split_path = DATASET / split

    x_path = split_path / f"X_{split}.txt"
    y_path = split_path / f"y_{split}.txt"
    subject_path = split_path / f"subject_{split}.txt"

    # Create normalized TSV staging files
    x_tsv = STAGING / f"X_{split}.tsv"
    y_tsv = STAGING / f"y_{split}.tsv"
    subject_tsv = STAGING / f"subject_{split}.tsv"

    print("Normalizing source files...")

    normalize_whitespace_file(x_path, x_tsv, 561)
    normalize_whitespace_file(y_path, y_tsv, 1)
    normalize_whitespace_file(subject_path, subject_tsv, 1)

    table_name = f"bronze_{split}"

    # Convert paths to SQL-compatible strings
    x_tsv = x_tsv.as_posix()
    y_tsv = y_tsv.as_posix()
    subject_tsv = subject_tsv.as_posix()

    query = f"""
        CREATE OR REPLACE TABLE {table_name} AS

        WITH measurements AS (

            SELECT
                ROW_NUMBER() OVER () AS row_id,
                *
            FROM read_csv(
                '{x_tsv}',
                delim='\\t',
                header=false,
                columns={{{column_definitions}}}
            )

        ),

        activities AS (

            SELECT
                ROW_NUMBER() OVER () AS row_id,
                activity_id
            FROM read_csv(
                '{y_tsv}',
                delim='\\t',
                header=false,
                columns={{'activity_id': 'INTEGER'}}
            )

        ),

        subjects AS (

            SELECT
                ROW_NUMBER() OVER () AS row_id,
                subject_id
            FROM read_csv(
                '{subject_tsv}',
                delim='\\t',
                header=false,
                columns={{'subject_id': 'INTEGER'}}
            )

        )

        SELECT
            m.row_id AS observation_id,
            s.subject_id,
            a.activity_id,
            '{split}' AS dataset_split,
            m.* EXCLUDE (row_id)

        FROM measurements m

        INNER JOIN activities a
            ON m.row_id = a.row_id

        INNER JOIN subjects s
            ON m.row_id = s.row_id
    """

    con.execute(query)

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count:,} records loaded.")

    return count


train_count = ingest_split("train")
test_count = ingest_split("test")


# --------------------------------------------------
# 5. INGESTION VALIDATION
# --------------------------------------------------

print("\n[4/4] Running ingestion validation...")

expected_train = 7352
expected_test = 2947

assert train_count == expected_train
assert test_count == expected_test

total_count = train_count + test_count

print(f"\nTraining records: {train_count:,}")
print(f"Testing records: {test_count:,}")
print(f"Total records: {total_count:,}")

# Check feature column count
feature_count = con.execute("""
    SELECT COUNT(*)
    FROM information_schema.columns
    WHERE table_name = 'bronze_train'
      AND column_name NOT IN (
          'observation_id',
          'subject_id',
          'activity_id',
          'dataset_split'
      )
""").fetchone()[0]

assert feature_count == 561

print(f"Feature columns validated: {feature_count}")

# Check participant coverage
participants = con.execute("""
    SELECT COUNT(DISTINCT subject_id)
    FROM (
        SELECT subject_id FROM bronze_train
        UNION ALL
        SELECT subject_id FROM bronze_test
    )
""").fetchone()[0]

print(f"Unique participants: {participants}")

assert participants == 30

print("\n========== INGESTION SUCCESSFUL ==========")
print(f"DuckDB database: {DB_PATH}")

con.close()
