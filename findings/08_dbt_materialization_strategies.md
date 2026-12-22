# 08 — dbt materialization strategies

## Objective
Explain view, table, incremental and ephemeral materializations and justify the BD Airlines design.

## Strategy comparison

| Strategy | Warehouse object | Refresh | When to choose |
|---|---|---|---|
| View | Logical view | Query-time evaluation | Lightweight staging, renaming, casting and standardization |
| Table | Physical table | Full rebuild on model execution | Reusable reporting marts, expensive joins and aggregations |
| Incremental | Physical table | Initial full load, then selected records | Large growing datasets with reliable change detection |
| Ephemeral | No standalone relation | Compiled into downstream SQL as a CTE | Small intermediate helper transformations |

Views avoid separate result storage but may repeat computation. Tables persist results and trade storage and rebuild compute for simpler consumer queries; results reflect the latest successful build. Incremental models require deliberate filtering and an appropriate write strategy, such as merge or append. Ephemeral models cannot be queried independently and can repeat logic across consumers.

![Materialization comparison](images/dbt_materialization_comparison.png)

## Implemented architecture

![Architecture](images/dbt_materialization_architecture.png)

| Model | Materialization | Records | Columns | Observed build duration |
|---|---|---:|---:|---:|
| stg_flights | View | 100 | 10 | 2.59 s |
| stg_bookings | View | 10,000 | 9 | 2.74 s |
| fct_bookings | Table | 10,000 | 23 | 2.24 s |

The staging models perform renaming, casting and string standardization without joins or aggregations. Views preserve independent query access for validation while avoiding additional result storage. The fact model joins the staging models and derives seven business metrics. A physical table provides a precomputed reporting dataset. The observed storage footprint was 393 KiB; the Snowflake relation is transient and rebuildable. The full dbt build completed in 10.93 seconds with 33 successful execution nodes, including 30 passing tests.

## Selection rationale and future scalability

![Selection rationale](images/dbt_materialization_selection.png)

Incremental processing is not justified by the observed small workload. At greater scale, evaluate reliable change detection, unique booking keys, deduplication, late-arriving records, deletes and idempotency. Flight changes must also trigger reprocessing of affected bookings; filtering only on booking timestamps could leave stale flight attributes. A full rebuild incorporates current upstream data without that additional tracking logic.

Ephemeral models are unnecessary because the staging views benefit from independent inspection and there is no distinct intermediate helper transformation. The reporting mart requires a directly queryable physical relation.

## Conclusion and limitations

Views and a table satisfy the implemented architecture and assignment requirements. Incremental and ephemeral are explained but intentionally not implemented. The recorded durations describe one synthetic workload, not a controlled performance or cost benchmark; concurrent model durations overlap. Reconsider materializations when volume, freshness requirements, query patterns or rebuild costs change.
