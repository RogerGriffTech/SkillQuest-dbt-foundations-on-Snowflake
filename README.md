# dbt foundations on Snowflake: sources, staging models, ref() and materializations

### Learning objective

Set up a dbt project against Snowflake and build a clean staging and marts layer from raw tables, understanding how dbt compiles and orders models.

### Expected findings

1) A dbt project connected to Snowflake (dbt Cloud or dbt Core with profiles.yml; no passwords committed).
2) sources.yml declaring at least two raw tables, with a freshness rule on one of them.
3) Two staging models (stg_) using source(), renaming and casting columns, materialized as views.
4) One mart model (fct_ or dim_) using ref(), materialized as a table, and a screenshot of the lineage graph from dbt docs.
5) A short note: the difference between view, table, incremental and ephemeral, and when you would choose each.
6) GitHub link plus the output of dbt build.

### Grading Rubric — Up to 25 XP

| Grading Criteria | Maximum XP |
|---|---:|
| Project setup and safe credentials | 5 |
| Sources and staging done correctly | 8 |
| ref() and lineage | 6 |
| Materializations explained with good choices | 6 |
| **Total** | **25** |
