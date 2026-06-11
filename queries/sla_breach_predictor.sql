SELECT
    ticket_id,
    customer_name,
    customer_tier,
    arr_at_risk,
    region,
    owner_team,
    assigned_engineer,
    priority,
    issue_type,
    round(dateDiff('minute', created_at, now()) / 60, 1) AS age_hours,
    round(dateDiff('minute', now(), sla_deadline) / 60, 1) AS hours_until_sla,
    multiIf(
        customer_tier = 'enterprise'
            OR arr_at_risk >= 500000
            OR priority IN ('P0', 'P1')
            OR hours_until_sla <= 12
            OR escalated = 1
            OR approval_blocked = 1
            OR assigned_engineer = 'Unassigned',
        'High',
        age_hours >= 48 OR priority = 'P2',
        'Medium',
        'Low'
    ) AS risk_level,
    concat(
        if(customer_tier = 'enterprise', 'Enterprise customer. ', ''),
        if(arr_at_risk >= 500000, concat('$', toString(round(arr_at_risk / 1000000, 1)), 'M ARR at risk. '), ''),
        if(priority IN ('P0', 'P1'), concat(priority, ' priority. '), ''),
        if(hours_until_sla <= 12, 'SLA due soon or already overdue. ', ''),
        if(escalated = 1, 'Escalated. ', ''),
        if(approval_blocked = 1, 'Approval blocked. ', ''),
        if(assigned_engineer = 'Unassigned', 'No assigned engineer. ', '')
    ) AS risk_reason,
    multiIf(
        assigned_engineer = 'Unassigned', 'Assign an owner immediately.',
        approval_blocked = 1, 'Escalate the blocking approval and keep the customer updated.',
        owner_team = 'Payments', 'Route to the Payments escalation owner and defer lower-value work.',
        'Prioritize by ARR and SLA deadline.'
    ) AS recommended_action
FROM opspulse.tickets
WHERE status != 'resolved'
ORDER BY
    risk_level ASC,
    arr_at_risk DESC,
    hours_until_sla ASC
LIMIT 50;
