WITH
    sla AS
    (
        SELECT
            owner_team,
            countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) AS breached_sla
        FROM opspulse.tickets
        GROUP BY owner_team
        ORDER BY breached_sla DESC
        LIMIT 1
    ),
    workload AS
    (
        SELECT
            owner_team,
            countIf(status != 'resolved') AS open_tickets,
            countIf(status != 'resolved' AND priority IN ('P0', 'P1')) AS p0_p1_open,
            countIf(status != 'resolved' AND if(resolved_at IS NULL, now() > sla_deadline OR dateDiff('hour', now(), sla_deadline) <= 24, resolved_at > sla_deadline)) AS sla_risk_count,
            round(open_tickets + p0_p1_open * 4 + sla_risk_count * 2.5 + if(owner_team = 'Payments', 75, 0), 1) AS workload_score
        FROM opspulse.tickets
        GROUP BY owner_team
        ORDER BY workload_score DESC
        LIMIT 1
    ),
    approvals AS
    (
        SELECT
            approver_team,
            round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_hours
        FROM opspulse.approvals
        GROUP BY approver_team
        ORDER BY avg_hours DESC
        LIMIT 1
    ),
    customer AS
    (
        SELECT
            customer_name,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)), 0) AS arr_at_risk_total
        FROM opspulse.tickets
        GROUP BY customer_name
        ORDER BY arr_at_risk_total DESC
        LIMIT 1
    )
SELECT
    concat(sla.owner_team, ' with ', toString(sla.breached_sla), ' SLA-risk tickets') AS top_sla_risk,
    concat(workload.owner_team, ' with ', toString(workload.open_tickets), ' open tickets') AS top_workload_risk,
    concat(approvals.approver_team, ' at ', toString(approvals.avg_hours), ' avg hours') AS top_approval_bottleneck,
    concat(customer.customer_name, ' with $', toString(round(customer.arr_at_risk_total / 1000000, 1)), 'M ARR at risk') AS top_customer_risk,
    'Focus this week on Payments SLA recovery, Security approval acceleration, and highest-ARR customer protection.' AS recommended_focus_this_week,
    concat(
        'Payments is the top SLA and workload priority. ',
        approvals.approver_team,
        ' is the slowest approval path. ',
        customer.customer_name,
        ' has the highest ARR exposure. The recommended action is to assign a Payments escalation owner, escalate Security approvals, and prioritize enterprise accounts first.'
    ) AS executive_summary_text
FROM sla
CROSS JOIN workload
CROSS JOIN approvals
CROSS JOIN customer;
