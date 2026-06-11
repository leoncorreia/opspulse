from __future__ import annotations

import csv
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path


SEED = 42
TODAY = date.today()
START_DATE = TODAY - timedelta(days=90)
SOURCE_END_DATE = TODAY - timedelta(days=8)
NULL = r"\N"

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

OWNER_TEAMS = [
    "Payments",
    "Billing",
    "Data Platform",
    "Identity",
    "Orders",
    "Fulfillment",
    "Customer Support",
]

CUSTOMERS = [
    {"customer_name": "Northstar Bank", "customer_tier": "enterprise", "arr_at_risk": 1250000.0, "region": "NA", "industry": "Financial Services", "health_score": 62, "account_owner": "Maya Reynolds"},
    {"customer_name": "Apex Retail Group", "customer_tier": "enterprise", "arr_at_risk": 980000.0, "region": "NA", "industry": "Retail", "health_score": 68, "account_owner": "Drew Campbell"},
    {"customer_name": "Helio Health", "customer_tier": "enterprise", "arr_at_risk": 860000.0, "region": "NA", "industry": "Healthcare", "health_score": 71, "account_owner": "Sofia Nguyen"},
    {"customer_name": "Summit Airlines", "customer_tier": "enterprise", "arr_at_risk": 740000.0, "region": "EMEA", "industry": "Travel", "health_score": 66, "account_owner": "Amir Haddad"},
    {"customer_name": "BluePeak Logistics", "customer_tier": "enterprise", "arr_at_risk": 690000.0, "region": "APAC", "industry": "Logistics", "health_score": 73, "account_owner": "Lena Brooks"},
    {"customer_name": "Cobalt Manufacturing", "customer_tier": "business", "arr_at_risk": 280000.0, "region": "NA", "industry": "Manufacturing", "health_score": 79, "account_owner": "Noah Stone"},
    {"customer_name": "Orbit Media", "customer_tier": "business", "arr_at_risk": 190000.0, "region": "EMEA", "industry": "Media", "health_score": 76, "account_owner": "Ivy Cohen"},
    {"customer_name": "Riverline SaaS", "customer_tier": "business", "arr_at_risk": 145000.0, "region": "NA", "industry": "Software", "health_score": 82, "account_owner": "Mateo Price"},
    {"customer_name": "BrightCart", "customer_tier": "startup", "arr_at_risk": 65000.0, "region": "APAC", "industry": "Ecommerce", "health_score": 88, "account_owner": "Nina Fox"},
    {"customer_name": "Foundry Labs", "customer_tier": "startup", "arr_at_risk": 42000.0, "region": "NA", "industry": "Technology", "health_score": 91, "account_owner": "Eli Hart"},
]

TEAM_CAPACITY = [
    {"owner_team": "Payments", "engineers_available": 3, "weekly_capacity_hours": 78, "current_oncall": "Avery Chen", "region": "NA"},
    {"owner_team": "Billing", "engineers_available": 3, "weekly_capacity_hours": 90, "current_oncall": "Sam Rivera", "region": "NA"},
    {"owner_team": "Data Platform", "engineers_available": 3, "weekly_capacity_hours": 96, "current_oncall": "Taylor Kim", "region": "NA"},
    {"owner_team": "Identity", "engineers_available": 2, "weekly_capacity_hours": 72, "current_oncall": "Elena Park", "region": "EMEA"},
    {"owner_team": "Orders", "engineers_available": 2, "weekly_capacity_hours": 70, "current_oncall": "Morgan White", "region": "NA"},
    {"owner_team": "Fulfillment", "engineers_available": 2, "weekly_capacity_hours": 68, "current_oncall": "Iris Cooper", "region": "APAC"},
    {"owner_team": "Customer Support", "engineers_available": 2, "weekly_capacity_hours": 64, "current_oncall": "Lena Ortiz", "region": "NA"},
]

ENGINEERS = {
    "Payments": ["Avery Chen", "Mina Patel", "Jordan Lee"],
    "Billing": ["Sam Rivera", "Priya Shah", "Chris Morgan"],
    "Data Platform": ["Taylor Kim", "Riley Brooks", "Nora Singh"],
    "Identity": ["Elena Park", "Diego Cruz"],
    "Orders": ["Morgan White", "Kai Thomas"],
    "Fulfillment": ["Iris Cooper", "Noah Evans"],
    "Customer Support": ["Lena Ortiz", "Owen Reed"],
}


def weighted_choice(items: list[tuple[str, int]]) -> str:
    values, weights = zip(*items)
    return random.choices(values, weights=weights, k=1)[0]


def random_dt(start: date = START_DATE, end: date = SOURCE_END_DATE) -> datetime:
    day_count = (end - start).days
    day = start + timedelta(days=random.randint(0, day_count - 1))
    return datetime.combine(
        day,
        time(random.randint(0, 23), random.randint(0, 59), random.randint(0, 59)),
    )


def clickhouse_ts(value: datetime | None) -> str:
    if value is None:
        return NULL
    return value.strftime("%Y-%m-%d %H:%M:%S")


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def choose_customer(owner_team: str) -> dict[str, object]:
    weights = []
    for customer in CUSTOMERS:
        tier = customer["customer_tier"]
        weight = 1
        if tier == "enterprise":
            weight = 6 if owner_team in {"Payments", "Billing"} else 4
        elif tier == "business":
            weight = 3
        weights.append((customer["customer_name"], weight))

    selected = weighted_choice(weights)
    for customer in CUSTOMERS:
        if customer["customer_name"] == selected:
            return customer
    raise RuntimeError("Customer selection failed")


def write_csv(path: Path, rows: list[dict[str, object]], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: NULL if row.get(column) is None else row.get(column) for column in columns})


def friday_dt() -> datetime:
    candidate = random_dt()
    days_until_friday = (4 - candidate.weekday()) % 7
    friday = candidate + timedelta(days=days_until_friday)
    if friday.date() >= TODAY:
        friday -= timedelta(days=7)
    return friday.replace(hour=random.randint(12, 21), minute=random.randint(0, 59), second=random.randint(0, 59))


def generate_deployments() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for idx in range(1, 221):
        service = weighted_choice(
            [
                ("payments-api", 32),
                ("billing-webhooks", 22),
                ("data-pipelines", 18),
                ("identity-service", 12),
                ("orders-api", 8),
                ("fulfillment-worker", 5),
                ("support-portal", 3),
            ]
        )
        owner_team = {
            "payments-api": "Payments",
            "billing-webhooks": "Billing",
            "data-pipelines": "Data Platform",
            "identity-service": "Identity",
            "orders-api": "Orders",
            "fulfillment-worker": "Fulfillment",
            "support-portal": "Customer Support",
        }[service]

        deployed_at = friday_dt() if owner_team == "Payments" and random.random() < 0.48 else random_dt()
        failed_probability = 0.18 if deployed_at.weekday() == 4 else 0.06
        if owner_team == "Payments":
            failed_probability += 0.08

        rows.append(
            {
                "deployment_id": f"dep_{idx:04d}",
                "deployed_at": clickhouse_ts(deployed_at),
                "service": service,
                "owner_team": owner_team,
                "version": f"v{random.randint(1, 4)}.{random.randint(0, 18)}.{idx}",
                "day_of_week": deployed_at.strftime("%A"),
                "status": "failed" if random.random() < failed_probability else "success",
            }
        )
    return sorted(rows, key=lambda row: row["deployed_at"])


def generate_incidents(deployments: list[dict[str, object]]) -> list[dict[str, object]]:
    weighted_deployments = []
    for deployment in deployments:
        weight = 5 if deployment["day_of_week"] == "Friday" else 1
        if deployment["owner_team"] == "Payments":
            weight += 2
        weighted_deployments.extend([deployment] * weight)

    rows: list[dict[str, object]] = []
    for idx in range(1, 66):
        linked = idx <= 52
        deployment = random.choice(weighted_deployments) if linked else None
        owner_team = str(deployment["owner_team"]) if deployment else weighted_choice([(team, 1) for team in OWNER_TEAMS])
        service = str(deployment["service"]) if deployment else owner_team.lower().replace(" ", "-")

        if deployment:
            started_at = datetime.strptime(str(deployment["deployed_at"]), "%Y-%m-%d %H:%M:%S") + timedelta(
                hours=random.randint(1, 36),
                minutes=random.randint(0, 59),
            )
        else:
            started_at = random_dt()

        duration_hours = clamp(random.gauss(8 if owner_team == "Payments" else 5, 3), 1, 30)
        resolved_at = started_at + timedelta(hours=duration_hours)

        rows.append(
            {
                "incident_id": f"inc_{idx:04d}",
                "started_at": clickhouse_ts(started_at),
                "resolved_at": clickhouse_ts(resolved_at if random.random() > 0.06 else None),
                "severity": weighted_choice([("sev1", 8), ("sev2", 34), ("sev3", 43), ("sev4", 15)]),
                "service": service,
                "owner_team": owner_team,
                "root_cause": weighted_choice(
                    [
                        ("deployment_regression", 48 if linked else 10),
                        ("capacity_saturation", 16),
                        ("third_party_dependency", 14),
                        ("bad_config", 12),
                        ("schema_mismatch", 10),
                    ]
                ),
                "related_deployment_id": deployment["deployment_id"] if deployment else None,
                "customer_impact": 1 if random.random() < (0.72 if owner_team == "Payments" else 0.42) else 0,
            }
        )
    return sorted(rows, key=lambda row: row["started_at"])


def generate_tickets(deployments: list[dict[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    payments_deployments = [row for row in deployments if row["owner_team"] == "Payments"]

    for idx in range(1, 241):
        deployment = random.choice(payments_deployments)
        deployed_at = datetime.strptime(str(deployment["deployed_at"]), "%Y-%m-%d %H:%M:%S")
        created_at = deployed_at + timedelta(hours=random.randint(2, 54), minutes=random.randint(0, 59))
        rows.append(ticket_row(idx, created_at, "Billing", "webhook_failure"))

    for idx in range(241, 1201):
        owner_team = weighted_choice(
            [
                ("Payments", 31),
                ("Billing", 17),
                ("Data Platform", 17),
                ("Identity", 12),
                ("Orders", 10),
                ("Fulfillment", 7),
                ("Customer Support", 6),
            ]
        )
        issue_type = {
            "Payments": [("payment_failure", 38), ("latency", 24), ("refund", 12), ("reconciliation", 14), ("api_error", 12)],
            "Billing": [("invoice_error", 28), ("webhook_failure", 24), ("tax_error", 14), ("subscription", 20), ("api_error", 14)],
            "Data Platform": [("pipeline_delay", 34), ("late_data", 22), ("schema_change", 18), ("data_quality", 16), ("access", 10)],
        }.get(owner_team, [("access", 24), ("latency", 22), ("bug", 24), ("request", 18), ("api_error", 12)])
        rows.append(ticket_row(idx, random_dt(), owner_team, weighted_choice(issue_type)))

    return sorted(rows, key=lambda row: row["created_at"])


def ticket_row(idx: int, created_at: datetime, owner_team: str, issue_type: str) -> dict[str, object]:
    priority = weighted_choice([("P0", 3), ("P1", 10), ("P2", 25), ("P3", 44), ("P4", 18)])
    sla_hours = {"P0": 2, "P1": 4, "P2": 12, "P3": 36, "P4": 72}[priority]
    sla_deadline = created_at + timedelta(hours=sla_hours)
    customer = choose_customer(owner_team)

    mean_resolution = {
        "Payments": 28,
        "Billing": 17,
        "Data Platform": 20,
        "Identity": 11,
        "Orders": 12,
        "Fulfillment": 9,
        "Customer Support": 8,
    }[owner_team]

    resolution_hours = clamp(random.gauss(mean_resolution, 10), 1, 120)
    breach_bias = 0.52 if owner_team == "Payments" else 0.17
    if owner_team == "Billing" and issue_type == "webhook_failure":
        breach_bias = 0.33
    if random.random() < breach_bias:
        resolution_hours = max(resolution_hours, sla_hours + random.randint(2, 30))

    status = weighted_choice([("resolved", 80), ("open", 11), ("pending_customer", 6), ("escalated", 3)])
    resolved_at = None if status in {"open", "pending_customer"} else created_at + timedelta(hours=resolution_hours)

    reopened = 1 if random.random() < (0.43 if owner_team == "Data Platform" else 0.13) else 0
    approval_blocked = 1 if random.random() < (
        0.42 if owner_team == "Payments" and customer["customer_tier"] == "enterprise"
        else 0.28 if owner_team in {"Payments", "Billing"} else 0.08
    ) else 0
    assigned_engineer = "Unassigned" if random.random() < (0.12 if owner_team == "Payments" else 0.04) else random.choice(ENGINEERS[owner_team])

    return {
        "ticket_id": f"tkt_{idx:05d}",
        "created_at": clickhouse_ts(created_at),
        "resolved_at": clickhouse_ts(resolved_at),
        "customer_tier": customer["customer_tier"],
        "issue_type": issue_type,
        "status": status,
        "priority": priority,
        "owner_team": owner_team,
        "assigned_engineer": assigned_engineer,
        "sla_deadline": clickhouse_ts(sla_deadline),
        "escalated": 1 if status == "escalated" or random.random() < (0.24 if owner_team == "Payments" else 0.08) else 0,
        "reopened": reopened,
        "source": weighted_choice([("portal", 46), ("email", 28), ("slack", 18), ("api", 8)]),
        "customer_name": customer["customer_name"],
        "arr_at_risk": customer["arr_at_risk"],
        "region": customer["region"],
        "approval_blocked": approval_blocked,
    }


def generate_approvals(tickets: list[dict[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    ticket_lookup = {ticket["ticket_id"]: ticket for ticket in tickets}
    for idx in range(1, 101):
        request_type = weighted_choice([("security", 34), ("finance", 19), ("legal", 14), ("platform", 18), ("manager", 15)])
        requested_at = random_dt()
        delay_hours = clamp(random.gauss({"security": 80, "legal": 43, "finance": 30, "platform": 22, "manager": 12}[request_type], 14), 2, 140)
        status = weighted_choice([("approved", 82), ("pending", 12), ("rejected", 6)])
        approved_at = None if status == "pending" else requested_at + timedelta(hours=delay_hours)
        linked_ticket = random.choice(tickets)["ticket_id"] if random.random() < 0.55 else None
        linked_ticket_row = ticket_lookup.get(linked_ticket) if linked_ticket else None
        fallback_customer = choose_customer("Payments" if request_type == "security" else weighted_choice([(team, 1) for team in OWNER_TEAMS]))

        rows.append(
            {
                "approval_id": f"apr_{idx:04d}",
                "requested_at": clickhouse_ts(requested_at),
                "approved_at": clickhouse_ts(approved_at),
                "request_type": request_type,
                "requester_team": weighted_choice([(team, 1) for team in OWNER_TEAMS]),
                "approver_team": {
                    "security": "Security",
                    "finance": "Finance",
                    "legal": "Legal",
                    "platform": "Platform Operations",
                    "manager": "Engineering Management",
                }[request_type],
                "status": status,
                "linked_ticket_id": linked_ticket,
                "customer_name": linked_ticket_row["customer_name"] if linked_ticket_row else fallback_customer["customer_name"],
                "arr_blocked": linked_ticket_row["arr_at_risk"] if linked_ticket_row else fallback_customer["arr_at_risk"],
            }
        )
    return sorted(rows, key=lambda row: row["requested_at"])


def print_story_checks(tickets: list[dict[str, object]], incidents: list[dict[str, object]], deployments: list[dict[str, object]], approvals: list[dict[str, object]]) -> None:
    payments = [row for row in tickets if row["owner_team"] == "Payments"]
    payments_breaches = sum(is_breached(row) for row in payments)
    data_reopens = sum(int(row["reopened"]) for row in tickets if row["owner_team"] == "Data Platform")
    billing_webhooks = sum(1 for row in tickets if row["owner_team"] == "Billing" and row["issue_type"] == "webhook_failure")
    friday_incidents = sum(1 for row in incidents if deployment_day(row, deployments) == "Friday")
    other_linked = sum(
        1
        for row in incidents
        if row["related_deployment_id"] not in {NULL, None}
        and deployment_day(row, deployments) != "Friday"
    )
    security_delays = approval_delays([row for row in approvals if row["approver_team"] == "Security"])
    other_delays = approval_delays([row for row in approvals if row["approver_team"] != "Security"])

    print(f"Wrote {len(tickets)} tickets, {len(incidents)} incidents, {len(deployments)} deployments, {len(approvals)} approvals.")
    print(f"Payments SLA breach rate: {payments_breaches / len(payments):.1%}")
    print(f"Billing webhook tickets: {billing_webhooks}")
    print(f"Friday deployment-linked incidents: {friday_incidents}; other linked incidents: {other_linked}")
    print(f"Security approval avg delay: {security_delays:.1f}h; other approvals: {other_delays:.1f}h")
    payments_arr = sum(float(row["arr_at_risk"]) for row in tickets if row["owner_team"] == "Payments" and is_breached(row))
    security_blocked = sum(float(row["arr_blocked"]) for row in approvals if row["approver_team"] == "Security" and row["status"] == "pending")
    print(f"Data Platform reopened tickets: {data_reopens}")
    print(f"Payments breached ARR at risk: ${payments_arr:,.0f}")
    print(f"Pending Security approval ARR blocked: ${security_blocked:,.0f}")


def is_breached(row: dict[str, object]) -> bool:
    resolved_at = row["resolved_at"]
    if resolved_at == NULL:
        return True
    return str(resolved_at) > str(row["sla_deadline"])


def deployment_day(incident: dict[str, object], deployments: list[dict[str, object]]) -> str | None:
    deployment_id = incident["related_deployment_id"]
    for deployment in deployments:
        if deployment["deployment_id"] == deployment_id:
            return str(deployment["day_of_week"])
    return None


def approval_delays(rows: list[dict[str, object]]) -> float:
    delays = []
    for row in rows:
        if row["approved_at"] == NULL:
            continue
        requested = datetime.strptime(str(row["requested_at"]), "%Y-%m-%d %H:%M:%S")
        approved = datetime.strptime(str(row["approved_at"]), "%Y-%m-%d %H:%M:%S")
        delays.append((approved - requested).total_seconds() / 3600)
    return sum(delays) / len(delays)


def main() -> None:
    random.seed(SEED)

    deployments = generate_deployments()
    incidents = generate_incidents(deployments)
    tickets = generate_tickets(deployments)
    approvals = generate_approvals(tickets)

    write_csv(
        DATA_DIR / "tickets.csv",
        tickets,
        ["ticket_id", "created_at", "resolved_at", "customer_tier", "issue_type", "status", "priority", "owner_team", "assigned_engineer", "sla_deadline", "escalated", "reopened", "source", "customer_name", "arr_at_risk", "region", "approval_blocked"],
    )
    write_csv(
        DATA_DIR / "incidents.csv",
        incidents,
        ["incident_id", "started_at", "resolved_at", "severity", "service", "owner_team", "root_cause", "related_deployment_id", "customer_impact"],
    )
    write_csv(
        DATA_DIR / "deployments.csv",
        deployments,
        ["deployment_id", "deployed_at", "service", "owner_team", "version", "day_of_week", "status"],
    )
    write_csv(
        DATA_DIR / "approvals.csv",
        approvals,
        ["approval_id", "requested_at", "approved_at", "request_type", "requester_team", "approver_team", "status", "linked_ticket_id", "customer_name", "arr_blocked"],
    )
    write_csv(
        DATA_DIR / "customers.csv",
        [
            {
                "customer_name": customer["customer_name"],
                "customer_tier": customer["customer_tier"],
                "region": customer["region"],
                "arr": customer["arr_at_risk"],
                "industry": customer["industry"],
                "health_score": customer["health_score"],
                "account_owner": customer["account_owner"],
            }
            for customer in CUSTOMERS
        ],
        ["customer_name", "customer_tier", "region", "arr", "industry", "health_score", "account_owner"],
    )
    write_csv(
        DATA_DIR / "team_capacity.csv",
        TEAM_CAPACITY,
        ["owner_team", "engineers_available", "weekly_capacity_hours", "current_oncall", "region"],
    )

    print_story_checks(tickets, incidents, deployments, approvals)
    print(f"Wrote {len(CUSTOMERS)} customers and {len(TEAM_CAPACITY)} team capacity rows.")


if __name__ == "__main__":
    main()
