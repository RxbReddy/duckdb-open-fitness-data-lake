# DuckDB Open Fitness Data Lake

A Python-powered analytical data pipeline built with **DuckDB**, using the UCI Human Activity Recognition (HAR) dataset to demonstrate modern data engineering concepts.

The project implements a medallion-style architecture (Bronze, Silver, and Gold), SQL-based analytics, data quality validation, and automated testing.

## Project Overview

This project processes smartphone sensor data collected from 30 participants performing six physical activities.

The pipeline transforms raw text files into structured analytical datasets using Python and DuckDB.

**Key technologies**
- Python
- DuckDB
- SQL
- Pandas
- Pytest

## Architecture

```text
UCI HAR Dataset
      |
      v
  Raw Files
      |
      v
+-------------------+
|   Bronze Layer    |
| Raw ingested data |
+-------------------+
      |
      v
+-------------------------+
|      Silver Layer       |
| Combined and enriched   |
| observations            |
+-------------------------+
      |
      v
+-------------------------+
|       Gold Layer        |
| Activity summaries      |
| Participant summaries   |
| Sensor summaries        |
+-------------------------+
      |
      v
  SQL Analytics
```

## Data Source

The project uses the publicly available UCI Human Activity Recognition Using Smartphones dataset.

- Dataset: https://archive.ics.uci.edu/dataset/240/human+activity+recognition+using+smartphones
- Participants: 30
- Activities: 6
- Training observations: 7,352
- Testing observations: 2,947
- Total observations: 10,299
- Sensor features: 561

The raw dataset is not included in this repository. Refer to `data/README.md` for download and setup instructions.

## Data Engineering Pipeline

### 1. Bronze Layer
- Ingests raw training and testing datasets.
- Loads feature and activity metadata.
- Preserves all 561 sensor feature definitions.
- Handles duplicate feature names using unique physical column names.
- Stores ingested data in DuckDB.

### 2. Silver Layer
- Combines training and testing observations.
- Enriches activity IDs with readable activity labels.
- Preserves the original dataset split.
- Creates the `silver_observations` table.

### 3. Gold Layer

Creates three analytical tables:

| Table | Description |
|---|---|
| `gold_activity_summary` | Activity-level observation and sensor summaries |
| `gold_subject_activity` | Participant-level activity summaries |
| `gold_sensor_summary` | Sensor measurement statistics by activity |

## Data Quality and Testing

The project includes automated validation for:

- Total observation counts.
- Unique participants and activities.
- Missing activity labels.
- Duplicate observation identifiers.
- Reconciliation between Silver and Gold tables.

Automated tests are implemented using Pytest.

## Project Structure

```text
duckdb-open-fitness-data-lake/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
│
├── outputs/
├── sql/
├── src/
├── tests/
│   └── test_pipeline.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git
- UCI HAR dataset

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/duckdb-open-fitness-data-lake.git

cd duckdb-open-fitness-data-lake
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Download the dataset

Download and extract the UCI HAR dataset into:

```text
data/raw/UCI HAR Dataset/
```

Follow `data/README.md` for the required directory structure.

### 5. Execute the pipeline

Run the scripts in order:

```powershell
python .\src\profile_dataset.py
python .\src\ingest_bronze.py
python .\src\verify_bronze.py
python .\src\build_silver.py
python .\src\explore_silver.py
python .\src\build_gold.py
python .\src\validate_pipeline.py
```

### 6. Run automated tests

```powershell
python -m pytest -v
```

The DuckDB database is generated locally at:

```text
data/processed/fitness.duckdb
```

## Project Goals

This project demonstrates practical experience with:

- Analytical database engineering.
- Python-based data ingestion.
- SQL transformations.
- Medallion data architecture.
- Data quality and validation.
- Analytical query execution with DuckDB.
- Automated testing and reproducible workflows.

## Future Improvements

Potential extensions include:
- Query performance benchmarking.
- Additional analytical data marts.
- Pipeline orchestration.
- Interactive analytics dashboards.
- Incremental ingestion and processing.

## License

The project code and the underlying dataset may have different licensing terms. Review the dataset's terms before redistributing any of its contents.