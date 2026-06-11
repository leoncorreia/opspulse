# OpsPulse Hex Handoff

Product name: OpsPulse: Enterprise SLA & Workload Optimizer

One-line pitch: OpsPulse helps enterprise operations leaders prevent SLA breaches by identifying overloaded teams, approval bottlenecks, customer revenue exposure, and the next best action.

## Visual Dashboard Layout

### 1. Title And Pitch

Visual type: Markdown/text block

Content:

```text
OpsPulse: Enterprise SLA & Workload Optimizer
Prevent SLA breaches by prioritizing overloaded teams, blocked approvals, and high-ARR customer risk.
```

Demo line: "This is the enterprise ops control tower: it turns queue data into a prioritized action plan."

### 2. KPI Card Row

SQL file: `queries/kpi_summary.sql`

Visual type: KPI cards

Columns to show:

- `open_tickets`
- `high_risk_sla_tickets`
- `total_arr_at_risk`
- `approval_blocked_tickets`
- `top_priority_team`
- `avg_approval_hours`
- `overloaded_team_count`

Sort order: one-row KPI output

Chart title: Executive Risk Snapshot

Demo line: "In one row, OpsPulse shows queue pressure, SLA risk, ARR exposure, blocked approvals, and the team needing attention first."

### 3. Executive Prioritization

SQL file: `queries/executive_prioritization.sql`

Visual type: ranked table

Columns to show:

- `priority_rank`
- `priority_area`
- `affected_team`
- `evidence`
- `customer_or_arr_impact`
- `recommended_action`
- `expected_business_value`

Sort order: `priority_rank` ascending

Chart title: What Should We Prioritize This Week?

Demo line: "Payments is ranked first because it combines SLA risk, workload, and customer ARR exposure."

### 4. Ops Copilot Recommendation

SQL file: `queries/ops_copilot_final_context.sql`

Visual type: single-row table plus Hex AI cell

Columns to show:

- `top_priority`
- `affected_team`
- `sla_evidence`
- `workload_evidence`
- `approval_evidence`
- `customer_impact_evidence`
- `recommended_actions`
- `expected_impact`
- `llm_prompt`

Sort order: one-row output

Chart title: Ops Copilot Context

Demo line: "The AI recommendation is grounded only in ClickHouse evidence, not a generic chatbot answer."

Use `hex/AI_CELL_PROMPT.md` as the prompt instructions for the Hex AI cell.

Optional additional AI workflows:

- `queries/ai_sla_rescue_context.sql`: add a SQL cell plus an AI cell titled "SLA Rescue Plan". Use the `llm_prompt` column as the AI input.
- `queries/ai_approval_escalation_context.sql`: add a SQL cell plus an AI cell titled "Approval Escalation Brief". Use the `llm_prompt` column as the AI input.

### 5. SLA Breach Predictor

SQL file: `queries/sla_breach_predictor.sql`

Visual type: filterable table

Columns to show:

- `ticket_id`
- `customer_name`
- `customer_tier`
- `arr_at_risk`
- `owner_team`
- `assigned_engineer`
- `priority`
- `age_hours`
- `hours_until_sla`
- `risk_level`
- `risk_reason`
- `recommended_action`

Sort order: `risk_level`, `arr_at_risk` descending, `hours_until_sla` ascending

Chart title: Tickets Most Likely To Breach

Demo line: "This moves the team from looking at backlog volume to knowing which tickets to save first."

### 6. Workload / Capacity

SQL file: `queries/capacity_adjusted_workload.sql`

Visual type: horizontal bar chart by `workload_score`, plus detail table

Columns to show:

- `owner_team`
- `engineers_available`
- `open_tickets`
- `p0_p1_open`
- `tickets_per_engineer`
- `weekly_capacity_hours`
- `workload_score`
- `capacity_status`
- `rebalance_recommendation`

Sort order: `workload_score` descending

Chart title: Capacity-Adjusted Workload

Demo line: "Payments is overloaded when SLA risk is adjusted for available engineers and on-call capacity."

### 7. Approval Bottlenecks

SQL file: `queries/approval_bottlenecks.sql`

Visual type: bar chart by `avg_approval_hours`, plus table

Columns to show:

- `approver_team`
- `approvals_pending`
- `avg_approval_hours`
- `blocked_enterprise_tickets`
- `arr_blocked_total`
- `bottleneck_reason`
- `recommended_action`

Sort order: `avg_approval_hours` descending

Chart title: Approval Bottlenecks Blocking Customer Work

Demo line: "Security is the slowest approval path, and it is blocking enterprise customer fixes."

### 8. Customer Impact / Account Health

SQL file: `queries/customer_account_health.sql`

Visual type: account risk table

Columns to show:

- `customer_name`
- `customer_tier`
- `industry`
- `region`
- `arr`
- `health_score`
- `open_tickets`
- `breached_sla`
- `account_risk_level`
- `recommended_action`

Sort order: `account_risk_level`, `arr` descending

Chart title: Account Health And ARR Exposure

Demo line: "OpsPulse shows which customers need attention first, not just which internal queue is red."

## First Hex Test Query

```sql
SELECT count() AS ticket_count
FROM opspulse.tickets;
```

Expected result: `1200`

## SQL Files To Paste Into Hex

- `queries/hex_smoke_test.sql`
- `queries/kpi_summary.sql`
- `queries/executive_prioritization.sql`
- `queries/ops_copilot_final_context.sql`
- `queries/ai_sla_rescue_context.sql`
- `queries/ai_approval_escalation_context.sql`
- `queries/sla_breach_predictor.sql`
- `queries/capacity_adjusted_workload.sql`
- `queries/approval_bottlenecks.sql`
- `queries/customer_account_health.sql`
- `queries/customer_impact.sql`
- `queries/team_workload_imbalance.sql`
- `queries/weekly_ops_review_summary.sql`
- `queries/ops_copilot_context.sql`

## Why This Is More Than BI

A BI dashboard shows what is red. OpsPulse tells the manager what to do next using ClickHouse-backed evidence: which team is overloaded, which approvals are blocking customer fixes, which accounts have ARR exposure, and what action should happen this week.

## Loader Warning

`scripts/load_to_clickhouse.py` is insert-only. Do not rerun it for existing populated tables unless they have been cleared first. For the final polish pass, only `customers` and `team_capacity` were loaded as new reference tables.
