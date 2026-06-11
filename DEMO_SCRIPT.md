# OpsPulse Demo Script

## 30-Second Pitch

Enterprise ops teams have too many queues and no clear priority order. Tickets, approvals, customer impact, and team capacity are scattered. OpsPulse brings this operational data into ClickHouse Cloud, analyzes it in Hex, and produces a prioritized recommendation for what to fix before customers are impacted.

## Crisp 3-Minute Demo

1. Open with the title: "OpsPulse: Enterprise SLA & Workload Optimizer."
2. Show the KPI row from `kpi_summary.sql`: open tickets, high-risk SLA tickets, ARR at risk, blocked approvals, and top priority team.
3. Show `executive_prioritization.sql`: Payments is priority #1, Security is the approval bottleneck, and enterprise ARR exposure is visible.
4. Show `capacity_adjusted_workload.sql`: Payments has 66 open tickets across 3 engineers, 22 tickets per engineer, and is overloaded.
5. Show `sla_breach_predictor.sql`: the dashboard names the tickets most likely to breach, with customer, ARR, owner, and action.
6. Show `approval_bottlenecks.sql`: Security approvals average 82.1 hours and block enterprise work.
7. Show `customer_account_health.sql`: Northstar Bank and other enterprise accounts surface as high-risk accounts.
8. End with `ops_copilot_final_context.sql` feeding the Hex AI cell: the recommendation is grounded in the ClickHouse evidence.

Optional AI extension if time allows:

- Show `ai_sla_rescue_context.sql` to generate an SLA rescue plan for the highest-value at-risk tickets.
- Show `ai_approval_escalation_context.sql` to generate a Security approval escalation brief.

## ClickHouse Value

ClickHouse Cloud is the analytics engine behind the control tower. It joins operational facts with account and capacity context, then computes SLA risk, workload pressure, approval delay, ARR exposure, and recommendation evidence fast enough for live review.

## Hex Value

Hex turns the ClickHouse queries into an executive workflow: KPI cards, ranked decision tables, drilldowns, and the AI recommendation cell all in one dashboard.

## GenAI Value

The AI layer is deliberately grounded. It uses `ops_copilot_final_context.sql` as the only source of truth and converts the evidence into a weekly ops recommendation a manager can act on.

## Tableau / PowerBI Difference

A dashboard tells you Payments is red. OpsPulse tells you why Payments matters, which customers are exposed, what approval blocker is slowing the work, how capacity is constrained, and what action to take this week.

## Closing Line

OpsPulse helps enterprise leaders reduce firefighting by turning scattered operational queues into a ranked, evidence-backed action plan.
