# 01 — Environment setup

## Objective

Establish a reproducible local dbt Core development environment connected to an isolated Snowflake environment for BD Airlines. Keep credentials outside version control and use a dedicated execution role.

## Technology stack

| Component | Configuration |
|---|---|
| Operating system | Windows 11 |
| Editor | VS Code |
| Python | 3.13.14 |
| pip | 26.3.1 |
| dbt Core | 1.12.8 |
| dbt-snowflake | 1.12.6 |
| Snowflake | Active trial account |
| dbt project / profile | bd_airlines |

![Development environment](images/environment_architecture.png)

## Snowflake provisioning

The setup script creates the database `BD_AIRLINES`, warehouse `BD_AIRLINES_WH` (X-Small, 60-second auto-suspend, auto-resume enabled, initially suspended), and schemas `RAW`, `STAGING`, and `MARTS`. These warehouse settings are the requested script configuration, not independently inspected runtime properties.

| Validation | Expected | Observed |
|---|---:|---:|
| Database lookup | 1 | 1 |
| Warehouse lookup | 1 | 1 |
| Schema lookup | 5 | 5 |

The five schemas were RAW, STAGING, MARTS, PUBLIC and INFORMATION_SCHEMA. The last two are Snowflake defaults.

## Role-based access control

`BD_AIRLINES_DBT_ROLE` was created and assigned to the local Snowflake user. Nine current grants and one future grant were verified. Database and warehouse USAGE are included in the current grants.

| Scope | Privileges |
|---|---|
| RAW | USAGE; SELECT on future tables |
| STAGING | USAGE, CREATE TABLE, CREATE VIEW |
| MARTS | USAGE, CREATE TABLE, CREATE VIEW |

![Permission matrix](images/permission_matrix.png)

Session validation with secondary roles disabled returned:

| Role | Warehouse | Database | Schema |
|---|---|---|---|
| BD_AIRLINES_DBT_ROLE | BD_AIRLINES_WH | BD_AIRLINES | STAGING |

Actual raw table SELECT access remains to be tested after ingestion. The role grants do not themselves provide write access to RAW.

## Local setup and connection evidence

A project-specific `.venv` was created and activated. Python and pip paths were verified inside the environment. Direct package versions are pinned in `requirements.txt`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
dbt init bd_airlines --skip-profile-setup
cd bd_airlines
dbt debug
```

Reported validation output:

```text
No broken requirements found.
```

```text
All checks passed!
```

The second result was reported after correcting the local dbt profile. These are reported output excerpts, not complete execution logs.

## Credential management

The intended profile location is `$HOME/.dbt/profiles.yml`, outside the repository. The repository also ignores `profiles.yml`, environment files, private key files, virtual environments and generated dbt artifacts. Password-based authentication using a session environment variable with the `DBT_ENV_SECRET_` prefix was proposed during troubleshooting. The final authentication method and corrected profile contents were not independently verified. Before committing, inspect staged files to confirm no credentials are present.

## Issues and resolutions

| Issue | Resolution |
|---|---|
| pip download connection reset (10054) | Retried installation successfully; underlying network cause unconfirmed. |
| Git branch divergence and Vim swap prompt | Completed merge and synchronized repository, as reported by the developer. |
| dbt authentication failure | Corrected profiles.yml; dbt debug subsequently passed. Exact incorrect setting was not disclosed. |

## Validation summary

![Environment validation](images/environment_validation.png)

Environment setup is complete based on the reported checks. Raw data loading, source freshness, model execution and lineage are subsequent milestones. Estimated rubric coverage is 5/25 XP, subject to credential safety verification and official grading.

## Related project files

- [Snowflake provisioning](../sql/setup_snowflake.sql)
- [Role permissions](../sql/permissions.sql)
- [Pinned dependencies](../requirements.txt)
- [dbt project configuration](../bd_airlines/dbt_project.yml)
