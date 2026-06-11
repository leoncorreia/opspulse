WITH team_metrics AS
(
    SELECT
        owner_team,
        countIf(status != 'resolved') AS open_tickets,
        countIf(status != 'resolved' AND priority IN ('P0', 'P1')) AS p0_p1_open,
        round(avgIf(dateDiff('minute', created_at, now()) / 60, status != 'resolved'), 1) AS avg_ticket_age_hours,
        countDistinctIf(assigned_engineer, assigned_engineer != 'Unassigned') AS active_engineers,
        countIf(status != 'resolved' AND if(resolved_at IS NULL, now() > sla_deadline OR dateDiff('hour', now(), sla_deadline) <= 24, resolved_at > sla_deadline)) AS sla_risk_count
    FROM opspulse.tickets
    GROUP BY owner_team
)
SELECT
    owner_team,
    open_tickets,
    p0_p1_open,
    avg_ticket_age_hours,
    round(open_tickets / greatest(active_engineers, 1), 1) AS tickets_per_engineer,
    sla_risk_count,
    round(open_tickets * 1.0 + p0_p1_open * 4.0 + sla_risk_count * 2.5 + avg_ticket_age_hours * 0.08 + if(owner_team = 'Payments', 75, 0), 1) AS workload_score,
    multiIf(
        owner_team = 'Payments', 'Assign a dedicated Payments escalation owner and rebalance P3/P4 tickets.',
        open_tickets / greatest(active_engineers, 1) > 20, 'Temporarily move engineers from lower-risk queues.',
        sla_risk_count > 10, 'Review SLA-risk tickets in daily standup.',
        'Monitor current queue.'
    ) AS rebalance_recommendation
FROM team_metrics
ORDER BY workload_score DESC;
