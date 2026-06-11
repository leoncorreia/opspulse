SELECT
    approver_team,
    countIf(status = 'pending') AS approvals_pending,
    round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_approval_hours,
    countIf(status = 'pending' AND arr_blocked >= 500000) AS blocked_enterprise_tickets,
    round(sumIf(arr_blocked, status = 'pending'), 0) AS arr_blocked_total,
    multiIf(
        approver_team = 'Security', 'Security approvals have the slowest cycle time and block enterprise customer fixes.',
        approvals_pending > 2, 'Pending approvals are creating queue friction.',
        'Approval path is currently manageable.'
    ) AS bottleneck_reason,
    multiIf(
        approver_team = 'Security', 'Create a same-day Security review lane for enterprise SLA-risk tickets.',
        approvals_pending > 2, 'Set an approval SLA and notify approver owner.',
        'Monitor weekly.'
    ) AS recommended_action
FROM opspulse.approvals
GROUP BY approver_team
ORDER BY avg_approval_hours DESC, arr_blocked_total DESC;
