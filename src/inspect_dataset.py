
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "UCI HAR Dataset"

print("\n=== DATASET INSPECTION ===\n")

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found at: {DATASET_PATH}"
    )

for path in sorted(DATASET_PATH.rglob("*")):
    if path.is_file():
        print(
            f"{path.relative_to(DATASET_PATH)} "
            f"| {path.stat().st_size:,} bytes"
        )

print("\n=== KEY FILES ===")

key_files = [
    "features.txt",
    "activity_labels.txt",
    "train/X_train.txt",
    "train/y_train.txt",
    "train/subject_train.txt",
    "test/X_test.txt",
    "test/y_test.txt",
    "test/subject_test.txt"
]

for filename in key_files:
    path = DATASET_PATH / filename
    print(f"{filename}: {'FOUND' if path.exists() else 'MISSING'}")
