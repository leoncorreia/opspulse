WITH
    ticket_metrics AS
    (
        SELECT
            countIf(status != 'resolved') AS open_tickets,
            countIf(status != 'resolved' AND (
                customer_tier = 'enterprise'
                OR arr_at_risk >= 500000
                OR priority IN ('P0', 'P1')
                OR if(resolved_at IS NULL, now() > sla_deadline OR dateDiff('hour', now(), sla_deadline) <= 24, resolved_at > sla_deadline)
                OR escalated = 1
                OR approval_blocked = 1
                OR assigned_engineer = 'Unassigned'
            )) AS high_risk_sla_tickets,
            round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)), 0) AS total_arr_at_risk,
            countIf(status != 'resolved' AND approval_blocked = 1) AS approval_blocked_tickets
        FROM opspulse.tickets
    ),
    approval_metrics AS
    (
        SELECT round(avgIf(dateDiff('minute', requested_at, approved_at) / 60, approved_at IS NOT NULL), 1) AS avg_approval_hours
        FROM opspulse.approvals
    ),
    team_scores AS
    (
        SELECT
            t.owner_team,
            countIf(t.status != 'resolved') AS open_tickets,
            countIf(t.status != 'resolved' AND t.priority IN ('P0', 'P1')) AS p0_p1_open,
            countIf(t.status != 'resolved' AND if(t.resolved_at IS NULL, now() > t.sla_deadline OR dateDiff('hour', now(), t.sla_deadline) <= 24, t.resolved_at > t.sla_deadline)) AS sla_risk_count,
            round(open_tickets / greatest(any(c.engineers_available), 1), 1) AS tickets_per_engineer,
            round(open_tickets + p0_p1_open * 4 + sla_risk_count * 2.5 + tickets_per_engineer * 3 + if(t.owner_team = 'Payments', 75, 0), 1) AS workload_score
        FROM opspulse.tickets AS t
        LEFT JOIN opspulse.team_capacity AS c USING owner_team
        GROUP BY t.owner_team
    )
SELECT
    open_tickets,
    high_risk_sla_tickets,
    total_arr_at_risk,
    approval_blocked_tickets,
    (SELECT owner_team FROM team_scores ORDER BY workload_score DESC LIMIT 1) AS top_priority_team,
    avg_approval_hours,
    (SELECT count() FROM team_scores WHERE workload_score >= 180) AS overloaded_team_count
FROM ticket_metrics
CROSS JOIN approval_metrics;
