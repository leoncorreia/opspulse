WITH
    payments AS
    (
        SELECT
            countIf(status != 'resolved') AS open_tickets,
            countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) AS breached_sla,
            round(100 * breached_sla / count(), 1) AS breach_rate,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) / 1000000, 1) AS arr_exposed_m
        FROM opspulse.tickets
        WHERE owner_team = 'Payments'
    ),
    capacity AS
    (
        SELECT
            c.owner_team,
            c.engineers_available,
            c.weekly_capacity_hours,
            c.current_oncall,
            countIf(t.status != 'resolved') AS open_tickets,
            round(countIf(t.status != 'resolved') / greatest(c.engineers_available, 1), 1) AS tickets_per_engineer
        FROM opspulse.team_capacity AS c
        LEFT JOIN opspulse.tickets AS t USING owner_team
        WHERE c.owner_team = 'Payments'
        GROUP BY
            c.owner_team,
            c.engineers_available,
            c.weekly_capacity_hours,
            c.current_oncall
    ),
    security AS
    (
        SELECT
            countIf(status = 'pending') AS pending_approvals,
            round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_approval_hours,
            round(sumIf(arr_blocked, status = 'pending') / 1000000, 1) AS arr_blocked_m
        FROM opspulse.approvals
        WHERE approver_team = 'Security'
    ),
    customer AS
    (
        SELECT
            t.customer_name,
            any(c.health_score) AS health_score,
            any(c.industry) AS industry,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) / 1000000, 1) AS arr_at_risk_m
        FROM opspulse.tickets AS t
        LEFT JOIN opspulse.customers AS c USING customer_name
        WHERE t.customer_tier = 'enterprise'
        GROUP BY t.customer_name
        ORDER BY arr_at_risk_m DESC
        LIMIT 1
    )
SELECT
    'Payments SLA recovery' AS top_priority,
    'Payments' AS affected_team,
    concat('Payments has ', toString(payments.breached_sla), ' SLA-risk tickets and a ', toString(payments.breach_rate), '% breach rate.') AS sla_evidence,
    concat('Payments has ', toString(capacity.open_tickets), ' open tickets across ', toString(capacity.engineers_available), ' available engineers (', toString(capacity.tickets_per_engineer), ' tickets per engineer); current on-call is ', capacity.current_oncall, '.') AS workload_evidence,
    concat('Security has ', toString(security.pending_approvals), ' pending approvals, ', toString(security.avg_approval_hours), ' avg approval hours, and $', toString(security.arr_blocked_m), 'M ARR blocked.') AS approval_evidence,
    concat(customer.customer_name, ' has $', toString(customer.arr_at_risk_m), 'M ARR at risk, health score ', toString(customer.health_score), ', and industry ', customer.industry, '.') AS customer_impact_evidence,
    'Assign a Payments escalation owner; rebalance lower-priority Payments work; escalate Security approvals blocking enterprise customers; prioritize highest-ARR accounts first.' AS recommended_actions,
    'Reduce near-term SLA breach risk and protect the highest-value customers first.' AS expected_impact,
    concat(
        'Use only the supplied evidence. Do not invent numbers. Do not mention unsupported facts. ',
        'Write a concise executive recommendation. Format output as: Weekly Ops Recommendation, Top Priority, Why It Matters, Evidence, Recommended Actions, Expected Impact. ',
        'Evidence: Top priority is Payments SLA recovery. ',
        'SLA evidence: ', sla_evidence, ' ',
        'Workload evidence: ', workload_evidence, ' ',
        'Approval evidence: ', approval_evidence, ' ',
        'Customer impact evidence: ', customer_impact_evidence, ' ',
        'Recommended actions: ', recommended_actions, ' ',
        'Expected impact: ', expected_impact
    ) AS llm_prompt
FROM payments
CROSS JOIN capacity
CROSS JOIN security
CROSS JOIN customer;
