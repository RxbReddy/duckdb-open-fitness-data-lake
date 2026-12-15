
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "UCI HAR Dataset"

def count_rows(path):
    with open(path, "r") as file:
        return sum(1 for line in file if line.strip())

def inspect_file(path):
    with open(path, "r") as file:
        first_line = file.readline().strip()
        return len(first_line.split())

print("\n========== DATA PROFILING ==========\n")

# 1. Inspect feature definitions
features_file = DATA / "features.txt"

features = []
with open(features_file, "r") as file:
    for line in file:
        parts = line.split(maxsplit=1)
        features.append(parts[1].strip())

print(f"Total features: {len(features)}")
print("First 5 features:")
for feature in features[:5]:
    print(f"  - {feature}")

# 2. Inspect activity definitions
print("\nActivity definitions:")

with open(DATA / "activity_labels.txt", "r") as file:
    for line in file:
        print(f"  {line.strip()}")

# 3. Inspect training and testing splits
for split in ["train", "test"]:

    print(f"\n--- {split.upper()} DATASET ---")

    split_path = DATA / split

    x_file = split_path / f"X_{split}.txt"
    y_file = split_path / f"y_{split}.txt"
    subject_file = split_path / f"subject_{split}.txt"

    x_rows = count_rows(x_file)
    y_rows = count_rows(y_file)
    subject_rows = count_rows(subject_file)

    feature_columns = inspect_file(x_file)

    print(f"Feature rows: {x_rows:,}")
    print(f"Activity rows: {y_rows:,}")
    print(f"Subject rows: {subject_rows:,}")
    print(f"Feature columns: {feature_columns}")

    print("\nRow alignment validation:")

    print(f"X and y match: {x_rows == y_rows}")
    print(f"X and subject match: {x_rows == subject_rows}")
    print(f"Feature count matches definitions: "
          f"{feature_columns == len(features)}")

    assert x_rows == y_rows == subject_rows
    assert feature_columns == len(features)

print("\n========== PROFILING COMPLETED ==========")
