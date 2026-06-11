WITH
    payments AS
    (
        SELECT
            countIf(status != 'resolved') AS open_tickets,
            countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) AS breached_sla,
            round(100 * breached_sla / count(), 1) AS breach_rate,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)), 0) AS arr_exposed
        FROM opspulse.tickets
        WHERE owner_team = 'Payments'
    ),
    security AS
    (
        SELECT
            countIf(status = 'pending') AS pending_approvals,
            round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_approval_hours,
            round(sumIf(arr_blocked, status = 'pending'), 0) AS arr_blocked_total
        FROM opspulse.approvals
        WHERE approver_team = 'Security'
    ),
    customer_risk AS
    (
        SELECT
            customer_name,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)), 0) AS arr_at_risk_total,
            countIf(status != 'resolved') AS open_tickets
        FROM opspulse.tickets
        WHERE customer_tier = 'enterprise'
        GROUP BY customer_name
        ORDER BY arr_at_risk_total DESC, open_tickets DESC
        LIMIT 1
    )
SELECT *
FROM
(
    SELECT
        1 AS priority_rank,
        'SLA breach recovery' AS priority_area,
        'Payments' AS affected_team,
        concat(toString(open_tickets), ' open tickets, ', toString(breached_sla), ' breached or at-risk SLA tickets, ', toString(breach_rate), '% breach rate') AS evidence,
        concat('$', toString(round(arr_exposed / 1000000, 1)), 'M ARR exposed') AS customer_or_arr_impact,
        'Assign a Payments escalation owner and rebalance lower-priority tickets today.' AS recommended_action,
        'Reduce near-term SLA breach risk for high-value customers.' AS expected_business_value
    FROM payments
    UNION ALL
    SELECT
        2,
        'Approval bottleneck',
        'Security',
        concat(toString(pending_approvals), ' pending approvals, ', toString(avg_approval_hours), ' average approval hours'),
        concat('$', toString(round(arr_blocked_total / 1000000, 1)), 'M ARR blocked'),
        'Escalate Security approvals tied to enterprise customer fixes.',
        'Unblock customer-facing work and reduce avoidable SLA misses.'
    FROM security
    UNION ALL
    SELECT
        3,
        'Customer revenue protection',
        'Enterprise accounts',
        concat(customer_name, ' has ', toString(open_tickets), ' open tickets'),
        concat('$', toString(round(arr_at_risk_total / 1000000, 1)), 'M ARR at risk'),
        'Prioritize the highest-ARR enterprise accounts before broad backlog cleanup.',
        'Protect renewal-sensitive accounts and focus leadership attention.'
    FROM customer_risk
)
ORDER BY priority_rank;
