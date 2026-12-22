import csv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

datasets = {
    "raw_flights.csv": [
        "ORIGIN",
        "DEST",
        "AIRCRAFT",
        "FLT_STATUS"
    ],
    "raw_bookings.csv": [
        "CABIN",
        "BKG_STATUS",
        "CHANNEL"
    ]
}

for filename, columns in datasets.items():

    with (DATA_DIR / filename).open(
        encoding="utf-8", newline=""
    ) as file:
        records = list(csv.DictReader(file))

    print(f"\n{filename}")
    print("-" * 65)

    for column in columns:

        whitespace_count = sum(
            row[column] != row[column].strip()
            for row in records
        )

        casing_count = sum(
            row[column].strip()
            != row[column].strip().upper()
            for row in records
        )

        print(
            f"{column:<15} "
            f"Whitespace: {whitespace_count:>5,} | "
            f"Casing: {casing_count:>5,}"
        )