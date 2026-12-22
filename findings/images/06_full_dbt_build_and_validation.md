# 06 — Full dbt build and validation

## Objective
Execute the complete BD Airlines dbt project on Snowflake in dependency order, validate its results and retain build evidence.

## Configuration and results
On December 22, 2026, `dbt build` ran with dbt Core 1.12.8, Snowflake adapter 1.12.6, target `dev`, and four threads. Discovery reported three models, 30 data tests, two sources and 569 macros. Sources were referenced, not recreated. Source freshness is a separate command.

![Build summary](images/dbt_build_summary.png)

The build completed in 10.93 seconds with PASS=33, WARN=0, ERROR=0, SKIP=0, NO-OP=0, REUSED=0, TOTAL=33. All three models and 30 tests succeeded.

## Dependency ordering
The two staging views started at 21:55:57 and completed at 21:55:59. All 16 staging tests passed before the fact table started at 21:56:01. The fact table completed at 21:56:03 with 10,000 rows, followed by 14 successful mart tests. The build finished at 21:56:05. Independent nodes ran concurrently; relationship tests depended on both referenced models. The successful run demonstrates ordering, not experimentally verified failure propagation.

![Execution sequence](images/dbt_build_execution_sequence.png)

## Execution performance

| Model | Materialization | Duration (s) | Status | Adapter rows affected |
|---|---|---:|---|---:|
| stg_flights | view | 2.5889 | success | 1 |
| stg_bookings | view | 2.7446 | success | 1 |
| fct_bookings | table | 2.2412 | success | 10000 |

The combined model durations were 7.57 seconds, overlapping because of concurrency. View creation responses of one affected row do not represent view cardinality. The previously validated views contained 100 flights and 10,000 bookings. The fact table is rebuilt, not incrementally appended. These timings are not a benchmark of materialization strategies.

![Model durations](images/dbt_model_execution_performance.png)

## Data quality

| Test type | Staging | Marts | Total |
|---|---:|---:|---:|
| Not null | 9/9 | 9/9 | 18/18 |
| Accepted values | 4/4 | 3/3 | 7/7 |
| Unique | 2/2 | 1/1 | 3/3 |
| Relationships | 1/1 | 1/1 | 2/2 |
| Total | 16/16 | 14/14 | 30/30 |

![Data quality scorecard](images/dbt_build_data_quality_scorecard.png)

All 30 artifact statuses were `pass`. The pasted failure count for the final uniqueness test was blank; its pass status was confirmed, but the numeric field was not independently verified. Ten build validation categories passed: resource discovery, staging materialization, concurrency, staging tests, dependency order, fact materialization, output count, mart tests, overall success and absence of errors/warnings/skips.

## Execution artifact inspection
`target/run_results.json` was inspected using PowerShell. Metadata: dbt 1.12.8; generated_at 2026-12-22T21:56:05.830465Z; invocation_id c94de8fb-026f-4930-9ffc-08041cf1abfd; elapsed_time 10.934631586074829; 33 results (3 success, 30 pass).

| Model | Snowflake query ID |
|---|---|
| stg_flights | 01c93fc3-020a-a6c4-0014-503e000400de |
| stg_bookings | 01c93fc3-020a-a586-0014-503e000370fa |
| fct_bookings | 01c93fc4-020a-a586-0014-503e00037106 |

Fact adapter response: 10,000 affected and inserted, zero updated, deleted and adapter-reported duplicates. The adapter duplicate metric is not a substitute for uniqueness testing.

![Artifact reconciliation](images/dbt_execution_artifact_reconciliation.png)

Nine artifact validation categories passed: artifact presence, version, invocation ID, elapsed time, model statuses, test statuses, query IDs, affected rows and total result count. Generated target files remain excluded from Git.

## Build evidence and conclusion
See [dbt build output](dbt_build_output.txt) for the supplied execution evidence (condensed transcription of the terminal output). For an exact complete log, retain the original terminal output separately. The full build succeeded and demonstrates dbt orchestration with integrated quality checks. The data is synthetic; no failure injection or performance benchmark was performed. The actual dbt docs lineage screenshot and materialization comparison remain separate deliverables.
