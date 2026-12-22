# 05 — Mart model and validation

## Objective
Build an analytics-ready booking fact table in Snowflake using dbt `ref()`, verify compilation and dependency resolution, and reconcile the resulting data against staging.

## Model design
`BD_AIRLINES.MARTS.FCT_BOOKINGS` has one row per passenger booking for a flight. It joins `stg_bookings` to `stg_flights` on `flight_id` using an inner join. Upstream uniqueness, non-null and relationships tests support the many-to-one join.

The 23 columns comprise eight booking attributes, eight flight attributes and seven derived metrics: route, flight duration in minutes, booking lead time in complete elapsed days, confirmed/cancelled/pending flags, and confirmed ticket value. Ticket value is fixed-point NUMBER(10,2), not recognized revenue. Seat capacity is non-additive at booking grain; use flight-grain capacity for occupancy.

![Mart architecture](images/mart_architecture.png)

## Schema generation and compilation
The default dbt schema naming convention would combine STAGING and marts into STAGING_MARTS. The custom `macros/generate_schema_name.sql` returns the target schema when no custom schema is specified, otherwise the trimmed custom schema. This is appropriate for the single-developer project but sacrifices default developer isolation in shared environments.

`dbt parse` and `dbt ls` discovered three models, two sources and 569 macros. The unused marts configuration warning disappeared. `dbt compile --select fct_bookings` resolved both references:

```sql
FROM BD_AIRLINES.STAGING.stg_bookings b
INNER JOIN BD_AIRLINES.STAGING.stg_flights f
    ON b.flight_id = f.flight_id
```

The manifest confirmed dependencies `model.bd_airlines.stg_bookings` and `model.bd_airlines.stg_flights`, materialization `table`, and relation `BD_AIRLINES.marts.fct_bookings`. The architecture illustration is conceptual; the actual dbt docs lineage screenshot remains a later deliverable.

## Materialization
`dbt run --select fct_bookings` completed successfully on dbt Core 1.12.8 / Snowflake adapter 1.12.6.

| Metric | Result |
|---|---|
| Model execution | 2.86 seconds |
| Total run | 7.57 seconds |
| Run summary | PASS=1 WARN=0 ERROR=0 SKIP=0 TOTAL=1 |
| Physical object | TRANSIENT table |
| Owner | BD_AIRLINES_DBT_ROLE |
| Rows / unique booking IDs | 10,000 / 10,000 |
| Columns | 23 |
| Reported storage | 402,432 bytes (393 KiB) |

Transient tables persist across sessions but have no Fail-safe and at most one day of Time Travel. This is appropriate for a rebuildable analytical model. Staging views evaluate their queries when accessed; the fact table stores results and requires rebuilding to reflect upstream changes.

Derived types: route VARCHAR; duration NUMBER(18,0); lead time NUMBER(25,0); flags NUMBER(1,0); confirmed ticket value NUMBER(10,2).

## Automated data quality
`dbt test --select fct_bookings` passed all 14 tests in 4.74 seconds with four threads. The project contains 30 tests (16 staging and 14 mart), all passed across separate runs. A full build remains outstanding. dbt tests do not automatically enforce physical NOT NULL constraints.

| Test type | Passed | Success rate |
|---|---:|---:|
| Not null | 9/9 | 100% |
| Accepted values | 3/3 | 100% |
| Unique | 1/1 | 100% |
| Relationships | 1/1 | 100% |

![Validation scorecard](images/mart_validation_scorecard.png)

## SQL reconciliation
`validations/validate_marts.sql` produced zero failures for all 12 individual integrity checks: missing and unexpected booking IDs; invalid flag combinations and three incorrect status flags; incorrect confirmed ticket value; invalid route, duration, lead time and capacity; confirmed bookings on cancelled flights. The two additional aggregate reconciliation categories (status distribution and cabin financial reconciliation) matched exactly, giving 14/14 successful categories. This is not exhaustive column-by-column source reconciliation.

| Status | Count | Share |
|---|---:|---:|
| Confirmed | 8,178 | 81.78% |
| Cancelled | 1,322 | 13.22% |
| Pending | 500 | 5.00% |

![Booking status](images/mart_booking_status_distribution.png)

| Cabin | Confirmed bookings | Staging value | Mart value |
|---|---:|---:|---:|
| Economy | 6,164 | $1,856,195.70 | $1,856,195.70 |
| Business | 1,613 | $1,608,564.33 | $1,608,564.33 |
| First | 401 | $917,185.24 | $917,185.24 |
| Total | 8,178 | $4,381,945.27 | $4,381,945.27 |

Financial difference: $0.00. Economy accounts for approximately 75.37% of confirmed bookings and 42.36% of confirmed ticket value; first class accounts for 4.90% and 20.93%, respectively.

![Financial reconciliation](images/mart_financial_reconciliation.png)

## Business findings
### Routes
![Route performance](images/mart_route_performance.png)

ATL–DFW leads with $562,274.71 across 1,087 confirmed bookings. ATL–MIA has 1,295 total bookings but a 24.40% cancellation rate; ATL–LAX has a 21.12% cancellation rate. Eight of the top ten routes originate from Atlanta, consistent with the synthetic hub design.

### Channels
| Channel | Bookings | Confirmed | Cancelled | Cancellation rate | Confirmed ticket value |
|---|---:|---:|---:|---:|---:|
| Web | 4,457 | 3,646 | 597 | 13.39% | $1,966,825.16 |
| Mobile | 3,558 | 2,881 | 488 | 13.72% | $1,567,089.66 |
| Travel agent | 1,496 | 1,248 | 176 | 11.76% | $655,284.38 |
| Call center | 489 | 403 | 61 | 12.47% | $192,746.07 |

![Channel performance](images/mart_booking_channel_performance.png)

Digital channels account for 8,015 bookings (80.15%) and $3,533,914.82 (80.65%) of confirmed ticket value. Travel agents have the lowest cancellation rate.

### Booking lead time
| Cabin | Confirmed bookings | Minimum days | Average days | Maximum days |
|---|---:|---:|---:|---:|
| First | 401 | 2 | 61.07 | 120 |
| Economy | 6,164 | 1 | 60.38 | 121 |
| Business | 1,613 | 2 | 60.22 | 121 |

![Booking lead time](images/mart_booking_lead_time.png)

The highest and lowest averages differ by only 0.85 days. Booking timestamps were generated independently of cabin class; these synthetic results are not evidence of real passenger behavior.

## Conclusion
The mart is physically materialized, retains all booking identifiers and reconciles financial totals exactly. The `ref()` dependencies and schema assignment are verified. Business queries and extra tests are portfolio enhancements. The full `dbt build`, actual docs lineage screenshot, materialization comparison note and final GitHub evidence remain to be completed.
