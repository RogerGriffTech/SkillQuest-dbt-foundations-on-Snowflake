# 02 — Raw data generation and loading

## Objective
Prepare two Snowflake raw sources for the BD Airlines dbt foundations assignment. Preserve a measurable baseline for staging transformations and verify access using the dedicated dbt role.

## Dataset design and generation

| Dataset | Grain | Records | Snowflake table |
|---|---|---:|---|
| Flights | One scheduled flight instance | 100 | BD_AIRLINES.RAW.RAW_FLIGHTS |
| Bookings | One passenger booking for a flight | 10,000 | BD_AIRLINES.RAW.RAW_BOOKINGS |

The synthetic generator uses Python's standard library and random seed 42, a 30-day forward flight schedule, ten airports centered on ATL, and capacity-constrained bookings. Airport codes are ATL, JFK, LAX, ORD, DFW, MIA, SFO, DEN, BOS and AUS. Dates are relative to generation time, so timestamps are not identical across runs. The CSVs intentionally contain mixed casing and surrounding whitespace. Raw business fields are VARCHAR; LOADED_AT is TIMESTAMP_NTZ and represents a simulated UTC source ingestion timestamp.

![Raw data pipeline](images/raw_data_pipeline.png)

![Synthetic dataset profile](images/synthetic_dataset_profile.png)

## Local validation

`src/generate_raw_data.py` creates the two CSVs under the ignored `data/` directory. `validations/validate_raw_data.py` reported 13/13 checks passed.

| Check | Result |
|---|---|
| Flight count | 100 |
| Booking count | 10,000 |
| Duplicate flight IDs | 0 |
| Duplicate booking IDs | 0 |
| Orphan bookings | 0 |
| Overbooked flights | 0 |
| Invalid arrivals | 0 |
| Bookings after departure | 0 |
| Missing values | 0 |
| Invalid ticket prices | 0 |
| Invalid routes | 0 |
| Invalid cancelled-flight bookings | 0 |
| Booking freshness | 0.06 hours; pass |

Scheduled seat capacity was 15,610; confirmed bookings were 8,178, giving an aggregate confirmed booking occupancy of 52.39%. Total capacity across all flights was 16,096. Capacity must not be summed repeatedly at booking grain.

## Snowflake ingestion and reconciliation

The tables were created using `sql/create_raw_tables.sql`. The CSV files were uploaded through Snowsight into the existing tables. Query history confirmed successful positional COPY INTO operations using automatically generated file formats and ON_ERROR=ABORT_STATEMENT. No persistent ingestion infrastructure was introduced.

`validations/validate_snowflake_raw.sql` was executed using BD_AIRLINES_DBT_ROLE with secondary roles disabled. The 15-category reconciliation summary counts the reported checks and aggregate comparisons, not individual dbt tests.

| Category | Local baseline | Snowflake | Status |
|---|---:|---:|---|
| Flight count | 100 | 100 | Pass |
| Booking count | 10,000 | 10,000 | Pass |
| Unique flight IDs | 100 | 100 | Pass |
| Unique booking IDs | 10,000 | 10,000 | Pass |
| Duplicate or null IDs | 0 | 0 | Pass |
| Orphans | 0 | 0 | Pass |
| Overbooked flights | 0 | 0 | Pass |
| Invalid arrivals | 0 | 0 | Pass |
| Bookings after departure | 0 | 0 | Pass |
| Cabin distribution | Baseline | Exact match | Pass |
| Booking status distribution | Baseline | Exact match | Pass |
| Confirmed ticket value | $4,381,945.27 | $4,381,945.27 | Pass |
| Formatting preservation | 7,712 | 4,620 | Exception |
| Freshness | Under 24 hours | 1.25 hours | Pass |
| Dedicated role read access | Required | Verified | Pass |

![Snowflake reconciliation](images/snowflake_reconciliation.png)

| Cabin | Bookings | Confirmed ticket value (local and Snowflake) |
|---|---:|---:|
| Economy | 7,519 | $1,856,195.70 |
| Business | 1,986 | $1,608,564.33 |
| First | 495 | $917,185.24 |
| Total | 10,000 | $4,381,945.27 |

Booking statuses: 8,178 confirmed, 1,322 cancelled, 500 pending. Confirmed ticket value is booking value, not recognized revenue.

![Financial reconciliation](images/financial_reconciliation.png)

## Formatting discrepancy and scope decision

`validations/validate_whitespace.py` independently measured whitespace and casing differences in the local CSVs. Snowflake diagnostics found no surrounding whitespace in the seven tested columns, while all local casing counts matched the Snowflake counts.

| Column | Local whitespace | Local casing | Snowflake whitespace | Snowflake casing |
|---|---:|---:|---:|---:|
| ORIGIN | 4 | 17 | 0 | 17 |
| DEST | 9 | 13 | 0 | 13 |
| AIRCRAFT | 7 | 100 | 0 | 100 |
| FLT_STATUS | 12 | 13 | 0 | 13 |
| CABIN | 1,034 | 1,492 | 0 | 1,492 |
| BKG_STATUS | 1,000 | 1,470 | 0 | 1,470 |
| CHANNEL | 1,033 | 1,515 | 0 | 1,515 |
| Total | 3,099 | 4,620 | 0 | 4,620 |

Seven aircraft field values had both types of inconsistency; the original combined count was therefore 7,712, not 7,719. The evidence strongly supports ingestion-time whitespace trimming. The original generated file formats and stage were no longer present, so the exact TRIM_SPACE setting could not be verified.

![Formatting discrepancy](images/formatting_discrepancy.png)

No discrepancy was observed in tested business aggregates. This is targeted aggregate and integrity reconciliation, not a complete field-by-field comparison. The local channel distribution was profiled but was not independently reconciled in the reported Snowflake queries.

The existing tables were retained because whitespace preservation is not required by the assignment. A production remediation could use an explicitly configured CSV file format with TRIM_SPACE=FALSE and validate staged data before reloading; this was not implemented. The remaining 4,620 casing inconsistencies are the staging baseline. TRIM can still be included defensively, but whitespace removal cannot be demonstrated on these loaded records.

## Readiness and next steps

Raw data preparation is complete with the documented exception. Next: declare both dbt sources, configure RAW_BOOKINGS freshness (warning over 24 hours, error over seven days), create staging views with source(), rename and cast columns, and standardize casing. The mart will use ref() and table materialization. Freshness is a point-in-time observation and must be checked again when configuring dbt.
