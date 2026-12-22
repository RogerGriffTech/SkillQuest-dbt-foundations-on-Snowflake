# 04 — Staging Models and Validation

## Objective
Build two Snowflake staging views using dbt `source()`, column renaming, explicit casting and string standardization. Preserve source grain and prepare consistent keys for the downstream booking fact model.

## Model design and compilation

![Staging architecture](images/staging_architecture.png)

| Model | Source | Grain | Materialization | Rows |
|---|---|---|---|---:|
| stg_flights | BD_AIRLINES.RAW.RAW_FLIGHTS | One scheduled flight instance | View | 100 |
| stg_bookings | BD_AIRLINES.RAW.RAW_BOOKINGS | One passenger booking for a flight | View | 10,000 |

Both models use a single SELECT without unnecessary CTEs, joins, filters or aggregations. View materialization is inherited from `dbt_project.yml`. The logical source names `source('raw', 'flights')` and `source('raw', 'bookings')` resolve to the physical raw tables. IDs are trimmed; categorical strings use `UPPER(TRIM(...))`; timestamps use `TIMESTAMP_NTZ`; seat capacity uses `INTEGER` (NUMBER(38,0)); ticket price uses fixed-point NUMBER(10,2). Strict casts expose malformed values instead of silently replacing them with NULL.

`dbt parse` succeeded and `dbt ls --resource-type model` discovered two models and two sources. `dbt compile --select stg_flights stg_bookings` generated both SQL files under `target/compiled/bd_airlines/models/staging/`. Inspection confirmed physical source resolution and preservation of transformation expressions. Compilation does not itself validate all data values or create views. Generated artifacts remain ignored by Git.

## Materialization

On December 22, 2026, dbt Core 1.12.8 with Snowflake adapter 1.12.6 executed `dbt run --select stg_flights stg_bookings` using four configured threads.

| Model | Duration | Result |
|---|---:|---|
| stg_flights | 1.05 s | SUCCESS |
| stg_bookings | 4.50 s | SUCCESS |
| Overall command | 7.72 s | PASS=2, WARN=0, ERROR=0, SKIP=0 |

`SHOW VIEWS` confirmed both objects in BD_AIRLINES.STAGING, owned by BD_AIRLINES_DBT_ROLE. The view definitions included dbt metadata identifying the model, version, profile and target. Counts reconciled exactly: 100 flights and 10,000 bookings. Views store query definitions rather than independent copies of the records.

## Automated data quality tests

![dbt test results](images/staging_dbt_test_results.png)

The staging `schema.yml` declares 16 generic data tests. `dbt parse` and `dbt ls --resource-type test` succeeded. `dbt test --select stg_flights stg_bookings` completed in 8.30 seconds with PASS=16, WARN=0, ERROR=0, SKIP=0.

| Category | Flights | Bookings | Passed |
|---|---:|---:|---:|
| not_null | 4 | 5 | 9 |
| unique | 1 | 1 | 2 |
| accepted_values | 1 | 3 | 4 |
| relationships | 0 | 1 | 1 |
| Total | 6 | 10 | 16 |

Unique and non-null flight identifiers, non-null booking flight references and the relationships test establish that every booking references exactly one existing flight in the tested data. These tests detect violations when run; they are not enforced foreign key constraints. Accepted-values tests alone do not reject NULLs.

## Manual transformation validation

The five query groups in `validations/validate_staging.sql` all returned expected results. These are separate from the 16 automated dbt tests.

### 1. Schema and casting
All 19 output columns matched their intended names and types. Snowflake reports VARCHAR as TEXT in information schema. Five intended conversions were verified: departure, arrival and booking timestamps; seat capacity NUMBER(38,0); ticket price NUMBER(10,2). Both loaded_at columns retained TIMESTAMP_NTZ.

### 2. String standardization

![String standardization](images/staging_string_standardization.png)

| Field | Raw inconsistencies | Staging inconsistencies |
|---|---:|---:|
| Origin airport | 17 | 0 |
| Destination airport | 13 | 0 |
| Aircraft type | 100 | 0 |
| Flight status | 13 | 0 |
| Cabin class | 1,492 | 0 |
| Booking status | 1,470 | 0 |
| Booking channel | 1,515 | 0 |
| Total | 4,620 | 0 |

The counts represent field values, not distinct records. Earlier ingestion diagnostics found no surrounding whitespace in the loaded raw tables despite its presence in the CSVs. Evidence supports ingestion-time trimming, but the temporary file format setting was not recovered. Staging demonstrates casing standardization; TRIM remains defensive and is not credited with removing the original CSV whitespace.

### 3. Financial reconciliation

![Financial reconciliation](images/staging_financial_reconciliation.png)

| Cabin | Confirmed bookings (each layer) | Raw ticket value | Staging ticket value | Difference |
|---|---:|---:|---:|---:|
| Economy | 6,164 | $1,856,195.70 | $1,856,195.70 | $0.00 |
| Business | 1,613 | $1,608,564.33 | $1,608,564.33 | $0.00 |
| First | 401 | $917,185.24 | $917,185.24 | $0.00 |
| Total | 8,178 | $4,381,945.27 | $4,381,945.27 | $0.00 |

Confirmed ticket value is not recognized revenue. Aggregate reconciliation confirms matching totals and counts, not exhaustive row-by-row equality.

### 4. Numeric and timestamp validity
Zero invalid seat capacities, invalid flight timestamps, invalid ticket prices or bookings after departure were found.

### 5. Identifier preservation
Zero missing or unexpected flight IDs and zero missing or unexpected booking IDs were found. Combined with uniqueness and count checks, this confirms preservation of source identifiers.

![Validation scorecard](images/staging_validation_scorecard.png)

## Authentication troubleshooting
Compilation initially failed with Snowflake error 000007: missing required password for MFA authentication. A PowerShell check confirmed the password environment variable was absent. A terminal session change is the likely cause, not independently confirmed. Restoring the session variable through a secure password prompt resolved compilation. No credentials are included here. Check the variable when resuming work in a new terminal; no permanent credential storage or additional authentication infrastructure was introduced.

The unused marts configuration warning is expected until the mart model is created. It is distinct from the zero test and model warning counts in execution summaries.

## Conclusion
Both staging views were compiled, materialized and validated successfully. All 16 automated tests and five manual validation categories passed. The next step is to build the booking fact table using `ref()` and verify lineage. Estimated rubric progress: 13/25 XP (unofficial).
