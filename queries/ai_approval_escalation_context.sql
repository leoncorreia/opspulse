WITH security_summary AS
(
    SELECT
        approver_team,
        countIf(status = 'pending') AS approvals_pending,
        round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_approval_hours,
        round(sumIf(arr_blocked, status = 'pending') / 1000000, 1) AS arr_blocked_m
    FROM opspulse.approvals
    WHERE approver_team = 'Security'
    GROUP BY approver_team
),
blocked_items AS
(
    SELECT
        approval_id,
        customer_name,
        request_type,
        requester_team,
        round(arr_blocked / 1000000, 1) AS arr_blocked_m,
        round(dateDiff('minute', requested_at, now()) / 60, 1) AS waiting_hours
    FROM opspulse.approvals
    WHERE approver_team = 'Security'
      AND status = 'pending'
    ORDER BY
        arr_blocked DESC,
        waiting_hours DESC
    LIMIT 8
),
blocked_evidence AS
(
    SELECT
        arrayStringConcat(
            groupArray(
                concat(
                    approval_id,
                    ' | customer=',
                    customer_name,
                    ' | requester_team=',
                    requester_team,
                    ' | request_type=',
                    request_type,
                    ' | ARR_blocked=$',
                    toString(arr_blocked_m),
                    'M | waiting_hours=',
                    toString(waiting_hours)
                )
            ),
            '\n'
        ) AS blocked_approval_evidence
    FROM blocked_items
)
SELECT
    'Approval Escalation Brief' AS ai_workflow,
    s.approver_team,
    s.approvals_pending,
    s.avg_approval_hours,
    s.arr_blocked_m,
    e.blocked_approval_evidence,
    concat(
        'Use only the supplied evidence. Do not invent numbers. ',
        'Write a concise approval escalation brief for a Security approval owner and ops leader. ',
        'Format as: Approval Escalation Brief, Why This Matters, Blocked Work, Escalation Ask, Expected Impact. ',
        'Summary: Security has ',
        toString(s.approvals_pending),
        ' pending approvals, ',
        toString(s.avg_approval_hours),
        ' average approval hours, and $',
        toString(s.arr_blocked_m),
        'M ARR blocked. Evidence: ',
        e.blocked_approval_evidence
    ) AS llm_prompt
FROM security_summary AS s
CROSS JOIN blocked_evidence AS e;
