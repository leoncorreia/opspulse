SELECT *
FROM
(
    SELECT
        'SLA risk' AS signal_type,
        'Payments SLA exposure' AS signal_name,
        'Payments' AS affected_team,
        'High' AS severity,
        'breached_sla' AS evidence_metric,
        toString(countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline))) AS evidence_value,
        concat('$', toString(round(sumIf(arr_at_risk, if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) / 1000000, 1)), 'M ARR exposed') AS business_impact,
        'Assign a Payments escalation owner and work highest-ARR tickets first.' AS recommended_action
    FROM opspulse.tickets
    WHERE owner_team = 'Payments'
    UNION ALL
    SELECT
        'Workload imbalance',
        'Payments open queue',
        'Payments',
        'High',
        'open_tickets',
        toString(countIf(status != 'resolved')),
        'Payments queue pressure increases near-term SLA risk.',
        'Rebalance lower-priority work away from Payments.'
    FROM opspulse.tickets
    WHERE owner_team = 'Payments'
    UNION ALL
    SELECT
        'Approval bottleneck',
        'Security approval delay',
        'Security',
        'High',
        'avg_approval_hours',
        toString(round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1)),
        concat('$', toString(round(sumIf(arr_blocked, status = 'pending') / 1000000, 1)), 'M ARR currently blocked'),
        'Create a same-day Security lane for enterprise SLA-risk tickets.'
    FROM opspulse.approvals
    WHERE approver_team = 'Security'
    UNION ALL
    SELECT
        'Customer impact',
        customer_name,
        'Enterprise accounts',
        'High',
        'arr_at_risk',
        concat('$', toString(round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) / 1000000, 1)), 'M'),
        'High-ARR customer exposure should determine priority order.',
        'Prioritize open SLA-risk tickets for this account.'
    FROM opspulse.tickets
    WHERE customer_tier = 'enterprise'
    GROUP BY customer_name
)
ORDER BY signal_type DESC, evidence_value DESC;
