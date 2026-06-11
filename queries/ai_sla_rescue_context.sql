WITH rescue_tickets AS
(
    SELECT
        ticket_id,
        customer_name,
        customer_tier,
        arr_at_risk,
        owner_team,
        assigned_engineer,
        priority,
        issue_type,
        round(dateDiff('minute', created_at, now()) / 60, 1) AS age_hours,
        round(dateDiff('minute', now(), sla_deadline) / 60, 1) AS hours_until_sla,
        approval_blocked,
        escalated
    FROM opspulse.tickets
    WHERE status != 'resolved'
      AND (
          customer_tier = 'enterprise'
          OR arr_at_risk >= 500000
          OR priority IN ('P0', 'P1')
          OR dateDiff('hour', now(), sla_deadline) <= 24
          OR escalated = 1
          OR approval_blocked = 1
          OR assigned_engineer = 'Unassigned'
      )
    ORDER BY
        arr_at_risk DESC,
        hours_until_sla ASC,
        priority ASC
    LIMIT 8
)
SELECT
    'SLA Rescue Plan' AS ai_workflow,
    count() AS tickets_to_rescue,
    round(sum(arr_at_risk) / 1000000, 1) AS arr_in_scope_m,
    arrayStringConcat(
        groupArray(
            concat(
                ticket_id,
                ' | customer=',
                customer_name,
                ' | tier=',
                customer_tier,
                ' | team=',
                owner_team,
                ' | owner=',
                assigned_engineer,
                ' | priority=',
                priority,
                ' | issue=',
                issue_type,
                ' | ARR=$',
                toString(round(arr_at_risk / 1000000, 1)),
                'M | hours_until_sla=',
                toString(hours_until_sla),
                ' | approval_blocked=',
                toString(approval_blocked),
                ' | escalated=',
                toString(escalated)
            )
        ),
        '\n'
    ) AS rescue_evidence,
    concat(
        'Use only the supplied evidence. Do not invent numbers. ',
        'Write a concise SLA rescue plan for an operations manager. ',
        'Format as: SLA Rescue Plan, Tickets To Save First, Why These Tickets, Actions For Today, Expected Impact. ',
        'Evidence: ',
        rescue_evidence
    ) AS llm_prompt
FROM rescue_tickets;
