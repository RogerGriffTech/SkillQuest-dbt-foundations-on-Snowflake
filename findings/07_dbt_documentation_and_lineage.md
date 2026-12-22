# 07 — dbt Documentation and Lineage

**Project:** BD Airlines (Big Data Airlines)  
**Date:** December 22, 2026  
**Environment:** dbt Core 1.12.8, dbt-snowflake 1.12.6, Snowflake, dev target

## Objective

Generate interactive dbt documentation and verify the automatically discovered source-to-mart dependencies. Capture the actual lineage graph required by the assignment.

## Documentation generation

From the `bd_airlines` project directory, with the virtual environment active and the Snowflake password supplied through the existing environment variable, run:

```powershell
dbt docs generate
Get-Item target/index.html, target/manifest.json, target/catalog.json |
    Select-Object Name, Length, LastWriteTime
```

The command discovered 3 models, 30 data tests, 2 sources and 569 macros, using 4 threads. Catalog generation completed at 22:04:13, approximately 13 seconds after the initial log message.

| Artifact | Bytes | Purpose |
|---|---:|---|
| index.html | 1,818,461 | Interactive documentation interface |
| manifest.json | 802,335 | Project definitions, configurations and dependencies |
| catalog.json | 9,194 | Warehouse relation and column metadata |

All three artifacts were present and nonempty. Documentation generation compiles the project and retrieves warehouse metadata; it does not rebuild the models.

## Local documentation website

```powershell
dbt docs serve
```

The local website opened successfully at the default local server address (`http://localhost:8080`). The overview showed the `raw` source group and `bd_airlines` project. Serving the generated files does not itself execute Snowflake queries. Stop the server with Ctrl+C when finished.

![Actual dbt documentation overview](images/dbt_documentation_overview.png)

## Fact model documentation

![Actual fct_bookings documentation](images/dbt_fact_model_documentation.png)

| Visible attribute | Observed result |
|---|---|
| Model | fct_bookings |
| Materialization | Table |
| Record count | 10,000 |
| Displayed storage size | 393 KB |
| Description | Analytics-ready booking fact table combining passenger bookings, flight attributes and derived metrics |
| Grain | One row per passenger booking for a flight |
| Column metadata | Visible, including ticket_price (NUMBER) and booking_status (TEXT) |
| Raw sources | bookings and flights |

The record count and displayed storage size agree with earlier Snowflake validation (402,432 bytes, or 393 KiB). The model has 23 columns and 14 tests as established in the previous mart validation and build; the screenshot does not show every column or test.

## Actual dbt lineage graph

![Actual dbt-generated lineage graph](images/dbt_lineage_graph.png)

The graph contains all five expected source/model nodes and four direct dependencies.

| Upstream | Downstream | Dependency expression |
|---|---|---|
| raw.bookings | stg_bookings | `source('raw', 'bookings')` |
| raw.flights | stg_flights | `source('raw', 'flights')` |
| stg_bookings | fct_bookings | `ref('stg_bookings')` |
| stg_flights | fct_bookings | `ref('stg_flights')` |

The source declarations resolve to `BD_AIRLINES.RAW.RAW_BOOKINGS` and `BD_AIRLINES.RAW.RAW_FLIGHTS`. The staging models are views in `BD_AIRLINES.STAGING`; the fact model is a table in `BD_AIRLINES.MARTS`.

### Engineering significance

- **Dependency resolution:** dbt discovers the DAG from source() and ref() rather than requiring manually maintained execution ordering.
- **Parallel execution:** independent staging models can run concurrently.
- **Data quality:** the preceding full build demonstrated that all 16 staging tests passed before the fact model ran, followed by 14 mart tests.
- **Impact analysis and troubleshooting:** the graph identifies upstream dependencies and downstream models affected by changes.
- **Documentation:** YAML descriptions and warehouse metadata are presented alongside the model definitions.

## Validation summary

| Category | Result |
|---|---|
| Documentation generation checks | 6/6 passed |
| Local documentation interface | Verified |
| Visible fact documentation checks | 8/8 passed |
| Source/model nodes | 5/5 verified |
| Direct dependency connections | 4/4 verified |
| Required lineage screenshot | Captured |

## Scope and limitations

The screenshots are actual user-captured dbt documentation evidence, converted from WebP to PNG without recreating the graph. The lineage view shows source/model dependencies, not column-level lineage or every test node. No additional warehouse resources or public documentation deployment were required. Generated target files remain excluded from Git; the findings and screenshots are retained instead.

## Conclusion

The documentation and lineage evidence completes the assignment requirement for a table-materialized mart using ref() with a screenshot from dbt docs. The graph agrees with the implemented SQL and the observed full build execution order.
