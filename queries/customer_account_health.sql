WITH ticket_metrics AS
(
    SELECT
        customer_name,
        countIf(status != 'resolved') AS open_tickets,
        countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) AS breached_sla
    FROM opspulse.tickets
    GROUP BY customer_name
)
SELECT
    c.customer_name,
    c.customer_tier,
    c.industry,
    c.region,
    c.arr,
    c.health_score,
    ifNull(t.open_tickets, 0) AS open_tickets,
    ifNull(t.breached_sla, 0) AS breached_sla,
    multiIf(
        c.customer_tier = 'enterprise' AND (c.health_score < 70 OR ifNull(t.breached_sla, 0) >= 80), 'Critical',
        c.customer_tier = 'enterprise' OR c.arr >= 500000 OR ifNull(t.open_tickets, 0) >= 10, 'High',
        ifNull(t.open_tickets, 0) >= 5, 'Medium',
        'Low'
    ) AS account_risk_level,
    multiIf(
        account_risk_level = 'Critical', 'Assign executive owner and prioritize all open SLA-risk tickets.',
        account_risk_level = 'High', 'Review in the weekly ops standup and protect renewal-sensitive work.',
        account_risk_level = 'Medium', 'Monitor account queue and prevent aging.',
        'Keep in normal queue.'
    ) AS recommended_action
FROM opspulse.customers AS c
LEFT JOIN ticket_metrics AS t USING customer_name
ORDER BY
    multiIf(account_risk_level = 'Critical', 1, account_risk_level = 'High', 2, account_risk_level = 'Medium', 3, 4),
    c.arr DESC;
