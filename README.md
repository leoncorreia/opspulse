# OpsPulse

OpsPulse: Enterprise SLA & Workload Optimizer

OpsPulse helps enterprise operations leaders prevent SLA breaches by identifying overloaded teams, approval bottlenecks, customer revenue exposure, and the next best action.

## Architecture

- ClickHouse Cloud: managed operational analytics database.
- Hex: dashboard, SQL analysis, and recommendation workflow.
- AI layer: manager-ready recommendation generated from query-backed evidence.
- Python scripts: synthetic data generation, controlled reset, insert-only loading, and validation.

## ClickHouse Role

ClickHouse stores and analyzes tickets, incidents, deployments, approvals, customers, team capacity, SLA deadlines, team ownership, customer names, ARR exposure, regions, and approval blockers. It is the source of truth for every dashboard metric and AI recommendation input.

## Hex Role

Hex is the control tower. Paste the SQL files from `queries/` into Hex cells, build dashboard sections, and use `ops_copilot_final_context.sql` as the source for the AI recommendation cell.

## AI Recommendation Layer

The AI layer uses `queries/ops_copilot_final_context.sql` as the only source of truth. Use the prompt in `hex/AI_CELL_PROMPT.md`. The expected output is a concise weekly ops recommendation with priority, evidence, actions, and impact.

## Setup Notes

```powershell
cd C:\Users\workl\Desktop\Study\opspulse
.\.venv\Scripts\python.exe .\scripts\validate_clickhouse_connection.py
.\.venv\Scripts\python.exe .\scripts\validate_hex_queries.py
```

## Demo Flow

1. Run `queries/hex_smoke_test.sql`.
2. Show KPI cards from `queries/kpi_summary.sql`.
3. Show `queries/executive_prioritization.sql`.
4. Drill into `queries/sla_breach_predictor.sql`.
5. Show `queries/capacity_adjusted_workload.sql`.
6. Show `queries/approval_bottlenecks.sql`.
7. Show `queries/customer_account_health.sql`.
8. End with `queries/ops_copilot_final_context.sql` and the Hex AI cell.

## Loader Safety Warning

`scripts/load_to_clickhouse.py` is insert-only. It will duplicate rows if rerun against populated tables. If a controlled reload is required, run `scripts/reset_demo_data.py` first, then run the loader exactly once.

Synthetic data is intentionally demo-oriented and should be disclosed as synthetic during the presentation.
