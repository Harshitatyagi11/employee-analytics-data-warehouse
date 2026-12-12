# Employee Analytics & Data Warehouse — Phase 1 and Phase 2

## Scope
This package implements:
- IBM HR source ingestion and 100K+ employee synthesis.
- Synthetic historical attribute changes for SCD Type 2.
- Staging schema and CSV loader.
- Normalized OLTP schema and staging-to-OLTP load.
- OLAP star schema, SCD2 employee dimension, fact tables.
- Stored procedures, CTEs, window functions, and validation queries.

Phase 3 OOP application layer, Phase 4 Streamlit UI, and Phase 5 deployment are
not included in this package.

## Assumptions to disclose
- IBM HR dataset is a snapshot and does not contain names, email addresses,
  exact hire dates, or salary history. Those values are synthetic.
- `MonthlyIncome` is multiplied by 12 and treated as annual salary.
- IBM `Attrition` is treated as a snapshot flag. It is not a dated termination
  event, so the provided attrition query is a snapshot metric.
- The generator keeps all IBM rows and adds synthetic employees to reach
  `--rows` (default 100,000).
- Around 20% of employees receive same-day attribute changes (salary,
  department, role, and a job-level increase where the employee is below level 5).
  Each changed attribute is represented as an individual history row.

## Requirements
- Python 3.11+
- MySQL 8.0+
- IBM CSV at `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`

## Setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` with your local MySQL credentials. Never commit `.env`.

## Run in order
1. Execute `sql/01_staging.sql` in MySQL Workbench.
2. Execute `sql/02_oltp.sql`.
3. Execute `sql/03_olap.sql`.
4. Put the IBM CSV in `data/raw/`.
5. From repository root run:
```powershell
python src/generate_data.py --rows 100000
```
6. Load generated CSVs:
```powershell
python src/load_staging.py
```
7. Execute `sql/04_load_oltp.sql` in Workbench.
8. Execute `sql/05_etl_procedures.sql` in Workbench.
9. Run:
```sql
CALL employee_olap_v2.sp_run_full_etl();
```
10. Execute `sql/06_analytics.sql`.

The schemas are separate (`employee_staging_v2`, `employee_oltp_v2`, `employee_olap_v2`)
and scripts do not DROP databases. The staging loader deletes/replaces only
the eight staging data tables before loading the generated batch. Do not run
it if you need to preserve a previous staging batch.

## Approximate volume at 100K employees
- 100,000 baseline employees
- 100,000 current employee rows
- about 60,000–80,000 history attribute rows (20% x 3–4 attributes)
- 200 projects
- roughly 100K–200K assignments
- 200,000 reviews

## Validation
```sql
SELECT COUNT(*) FROM employee_staging_v2.stg_employee_baseline;
SELECT COUNT(*) FROM employee_staging_v2.stg_employees;
SELECT COUNT(*) FROM employee_staging_v2.stg_historical_changes;
SELECT COUNT(*) FROM employee_oltp_v2.employees;
SELECT COUNT(*) FROM employee_olap_v2.dim_employee;
SELECT COUNT(*) FROM employee_olap_v2.fact_performance_reviews;
SELECT COUNT(*) FROM employee_olap_v2.fact_project_assignments;

-- Must return zero rows: each employee has exactly one current version.
SELECT employee_id FROM employee_olap_v2.dim_employee
GROUP BY employee_id HAVING SUM(is_current=1)<>1;
```

## Rebuild note
`sp_rebuild_dim_employee_scd2` performs a full rebuild of the employee
dimension from baseline plus historical events. The full ETL refresh clears
the fact tables before rebuilding. This is appropriate for a reproducible
synthesized dataset, but is not a production incremental CDC design.

## Diagrams
Editable Mermaid diagram sources are in `diagrams/`. Import/render them in a
Mermaid-compatible editor or use them as the source for Draw.io diagrams.

## Git
Suggested commit sequence (from the repository root):
```powershell
git init
git branch -M main
git add .gitignore .env.example requirements.txt README_PHASE1_PHASE2.md
git add src/ diagrams/ sql/01_staging.sql sql/02_oltp.sql sql/03_olap.sql
git commit -m "Add Phase 1 data synthesis and database design"
git switch -c feature/phase-2-etl
git add sql/04_load_oltp.sql sql/05_etl_procedures.sql sql/06_analytics.sql
git commit -m "Add Phase 2 OLTP load and warehouse ETL"
```
Then push the branch and open a Pull Request to `main` on GitHub. Only commit
the source CSV if its license permits. Keep raw/generated data and credentials
out of Git. Add the `.gitignore` included here.
