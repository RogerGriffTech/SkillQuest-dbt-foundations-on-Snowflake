# 03 — Source declarations and freshness

## Objective
Declare two existing Snowflake raw tables as dbt sources, verify source resolution and configure and execute a freshness rule for bookings.

## Source declarations
The project uses dbt Core 1.12.8 and Snowflake adapter 1.12.6. `bd_airlines/models/staging/sources.yml` maps logical source names to physical tables in `BD_AIRLINES.RAW`.

| Logical source | Physical table | Verified rows |
|---|---|---:|
| `raw.flights` | `RAW_FLIGHTS` | 100 |
| `raw.bookings` | `RAW_BOOKINGS` | 10,000 |

![Source resolution architecture](images/source_resolution_architecture.png)

`source('raw', 'flights')` resolves to `BD_AIRLINES.RAW.RAW_FLIGHTS`; the bookings reference resolves similarly. Centralized declarations support dependency tracking, documentation and freshness monitoring without hardcoding physical names in models.

## Validation and compilation

```powershell
dbt parse
dbt ls --resource-type source
dbt show --inline "SELECT COUNT(*) AS RECORD_COUNT FROM {{ source('raw', 'flights') }}"
dbt show --inline "SELECT COUNT(*) AS RECORD_COUNT FROM {{ source('raw', 'bookings') }}"
```

Parsing succeeded and source discovery returned:

```text
Found 2 sources, 568 macros
source:bd_airlines.raw.bookings
source:bd_airlines.raw.flights
```

Both preview queries returned the expected counts. Unlike parsing and listing, `dbt show` executes SQL against Snowflake. The initial preview failed because MFA authentication reported a missing password parameter. Authentication was subsequently resolved and both queries succeeded; the exact corrective action was not confirmed. The unused staging and marts configuration warnings are expected until models are created.

## Freshness policy
The bookings source has the following table-level configuration:

```yaml
config:
  loaded_at_field: LOADED_AT
  freshness:
    warn_after:
      count: 24
      period: hour
    error_after:
      count: 7
      period: day
```

This policy suits the simulated analytical reporting workload, not real-time reservation operations. Freshness compares the latest source timestamp against the measurement time. It does not establish completeness or record validity.

## Execution results

```powershell
dbt source freshness
```

```text
Pulling freshness from warehouse metadata tables for 0 sources
1 of 1 START freshness of raw.bookings [RUN]
1 of 1 PASS freshness of raw.bookings [PASS in 1.36s]
Finished running 1 source in 0 hours 0 minutes and 1.50 seconds (1.50s).
Done.
```

The zero metadata-based sources is expected because `LOADED_AT` was explicitly configured. The generated `target/sources.json` artifact reported:

| Field | Value |
|---|---|
| unique_id | source.bd_airlines.raw.bookings |
| max_loaded_at | 2026-12-22T17:04:39+00:00 |
| snapshotted_at | 2026-12-22T19:46:05.444000+00:00 |
| max_loaded_at_time_ago_in_s | 9686.444 |
| status | pass |

The source was 2.69 hours old, consuming 11.21% of the warning threshold, with 21.31 hours remaining at measurement time.

![Source freshness results](images/source_freshness_results.png)

Source freshness is executed separately from `dbt build`. A production scheduler could use the freshness result to alert or conditionally run downstream models.

## Validation summary

![Source validation scorecard](images/source_validation_scorecard.png)

All nine consolidated project validation categories passed. These are not nine individual dbt tests.

## Limitations and scope
- `LOADED_AT` contains synthetic ingestion timestamps, not independently captured Snowflake load times.
- Warning and error conditions were configured but not deliberately simulated.
- The exact authentication correction was not confirmed.
- Generated dbt artifacts remain excluded from Git; relevant evidence is recorded here.
- No additional orchestration or Snowflake objects were required.

## Conclusion
Both source declarations were recognized and queried successfully. The bookings freshness rule executed and passed against the existing data. The project is ready for staging model development.
