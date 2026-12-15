# Dataset Setup

This project uses the UCI Human Activity Recognition Using Smartphones dataset.

**Official dataset:** https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones

## Setup Instructions

1. Download the dataset from the official UCI repository.
2. Extract the downloaded archive.
3. Place the extracted `UCI HAR Dataset` directory inside `data/raw/`.

Expected directory structure:

```text
data/
├── raw/
│   └── UCI HAR Dataset/
│       ├── train/
│       ├── test/
│       ├── features.txt
│       └── activity_labels.txt
├── processed/
└── README.md
```

The raw dataset and generated DuckDB database are intentionally excluded from Git version control.