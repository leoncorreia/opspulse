WITH customer_issue_counts AS
(
    SELECT
        customer_name,
        issue_type,
        count() AS issue_count
    FROM opspulse.tickets
    GROUP BY
        customer_name,
        issue_type
),
customer_ticket_metrics AS
(
    SELECT
        customer_name,
        any(customer_tier) AS customer_tier,
        any(region) AS region,
        countIf(status != 'resolved') AS open_tickets,
        countIf(if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)) AS breached_sla,
        round(sumIf(arr_at_risk, status != 'resolved' OR if(resolved_at IS NULL, now() > sla_deadline, resolved_at > sla_deadline)), 0) AS arr_at_risk_total
    FROM opspulse.tickets
    GROUP BY customer_name
),
top_issue AS
(
    SELECT
        customer_name,
        argMax(issue_type, issue_count) AS top_issue_type
    FROM customer_issue_counts
    GROUP BY customer_name
)
SELECT
    c.customer_name,
    c.customer_tier,
    c.region,
    c.open_tickets,
    c.breached_sla,
    c.arr_at_risk_total AS arr_at_risk,
    t.top_issue_type,
    multiIf(
        c.customer_tier = 'enterprise' AND c.arr_at_risk_total >= 1000000, 'Critical',
        c.customer_tier = 'enterprise' OR c.arr_at_risk_total >= 500000, 'High',
        c.open_tickets >= 5, 'Medium',
        'Low'
    ) AS account_risk_level,
    multiIf(
        account_risk_level = 'Critical', 'Assign executive owner and prioritize all open SLA-risk tickets.',
        account_risk_level = 'High', 'Prioritize this account before lower-ARR backlog work.',
        'Monitor through normal queue.'
    ) AS recommended_action
FROM customer_ticket_metrics AS c
LEFT JOIN top_issue AS t USING customer_name
ORDER BY arr_at_risk_total DESC, breached_sla DESC;
