WITH team_metrics AS
(
    SELECT
        owner_team,
        countIf(status != 'resolved') AS open_tickets,
        countIf(status != 'resolved' AND priority IN ('P0', 'P1')) AS p0_p1_open,
        countIf(status != 'resolved' AND if(resolved_at IS NULL, now() > sla_deadline OR dateDiff('hour', now(), sla_deadline) <= 24, resolved_at > sla_deadline)) AS sla_risk_count
    FROM opspulse.tickets
    GROUP BY owner_team
)
SELECT
    c.owner_team,
    c.engineers_available,
    ifNull(t.open_tickets, 0) AS open_tickets,
    ifNull(t.p0_p1_open, 0) AS p0_p1_open,
    round(ifNull(t.open_tickets, 0) / greatest(c.engineers_available, 1), 1) AS tickets_per_engineer,
    c.weekly_capacity_hours,
    round(
        ifNull(t.open_tickets, 0)
        + ifNull(t.p0_p1_open, 0) * 4
        + ifNull(t.sla_risk_count, 0) * 2.5
        + tickets_per_engineer * 3
        + if(c.owner_team = 'Payments', 75, 0),
        1
    ) AS workload_score,
    multiIf(
        workload_score >= 300, 'Overloaded',
        workload_score >= 180, 'At Risk',
        'Healthy'
    ) AS capacity_status,
    multiIf(
        c.owner_team = 'Payments', concat('Current on-call ', c.current_oncall, ' should own SLA recovery; shift P3/P4 work to lower-risk queues.'),
        workload_score >= 300, 'Add temporary coverage or reduce intake this week.',
        workload_score >= 180, 'Monitor daily and rebalance if P0/P1 volume rises.',
        'No immediate capacity action required.'
    ) AS rebalance_recommendation
FROM opspulse.team_capacity AS c
LEFT JOIN team_metrics AS t USING owner_team
ORDER BY workload_score DESC;
