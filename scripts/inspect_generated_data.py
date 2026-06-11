from __future__ import annotations

import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
NULLS = {"", r"\N", "NULL", "null", "nan", "NaN"}


def read_csv(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run scripts/generate_data.py first.")
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_ts(value: str) -> datetime | None:
    if value in NULLS:
        return None
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")


def breached_sla(ticket: dict[str, str]) -> bool:
    resolved_at = parse_ts(ticket["resolved_at"])
    sla_deadline = parse_ts(ticket["sla_deadline"])
    return resolved_at is None or bool(sla_deadline and resolved_at > sla_deadline)


def open_ticket(ticket: dict[str, str]) -> bool:
    return ticket["status"] != "resolved"


def print_counter(title: str, counter: Counter[str]) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    for key, count in counter.most_common():
        print(f"{key}: {count}")


def print_sorted_amounts(title: str, values: dict[str, float], suffix: str = "") -> None:
    print(f"\n{title}")
    print("-" * len(title))
    for key, value in sorted(values.items(), key=lambda item: item[1], reverse=True):
        print(f"{key}: {value:,.1f}{suffix}")


def main() -> None:
    tickets = read_csv("tickets")
    approvals = read_csv("approvals")

    tickets_by_team = Counter(row["owner_team"] for row in tickets)
    sla_risk_by_team = Counter(row["owner_team"] for row in tickets if breached_sla(row))
    open_p0_p1_by_team = Counter(
        row["owner_team"]
        for row in tickets
        if open_ticket(row) and row["priority"] in {"P0", "P1"}
    )

    age_totals: dict[str, float] = defaultdict(float)
    age_counts: dict[str, int] = defaultdict(int)
    for row in tickets:
        if not open_ticket(row):
            continue
        created_at = parse_ts(row["created_at"])
        if created_at is None:
            continue
        age_totals[row["owner_team"]] += (datetime.now() - created_at).total_seconds() / 3600
        age_counts[row["owner_team"]] += 1

    avg_age_by_team = {
        team: age_totals[team] / age_counts[team]
        for team in age_counts
    }

    approval_delay_totals: dict[str, float] = defaultdict(float)
    approval_delay_counts: dict[str, int] = defaultdict(int)
    for row in approvals:
        requested_at = parse_ts(row["requested_at"])
        approved_at = parse_ts(row["approved_at"])
        if requested_at is None or approved_at is None:
            continue
        approval_delay_totals[row["approver_team"]] += (approved_at - requested_at).total_seconds() / 3600
        approval_delay_counts[row["approver_team"]] += 1

    avg_approval_delay = {
        team: approval_delay_totals[team] / approval_delay_counts[team]
        for team in approval_delay_counts
    }

    arr_at_risk_by_team: dict[str, float] = defaultdict(float)
    customer_risk: dict[str, float] = defaultdict(float)
    for row in tickets:
        if not (open_ticket(row) or breached_sla(row)):
            continue
        arr = float(row["arr_at_risk"])
        arr_at_risk_by_team[row["owner_team"]] += arr
        customer_risk[row["customer_name"]] += arr

    print("OpsPulse generated data inspection")
    print("==================================")
    print_counter("Tickets by owner_team", tickets_by_team)
    print_counter("SLA risk by owner_team", sla_risk_by_team)
    print_counter("Open P0/P1 by owner_team", open_p0_p1_by_team)
    print_sorted_amounts("Average open ticket age by owner_team", avg_age_by_team, " hours")
    print_sorted_amounts("Average approval delay by approver_team", avg_approval_delay, " hours")
    print_sorted_amounts("ARR at risk by owner_team", arr_at_risk_by_team, " USD")

    print("\nTop customer impact accounts")
    print("----------------------------")
    for customer, arr in sorted(customer_risk.items(), key=lambda item: item[1], reverse=True)[:5]:
        print(f"{customer}: ${arr:,.0f}")

    print("\nStory checks")
    print("------------")
    print(f"Payments SLA-risk tickets: {sla_risk_by_team['Payments']}")
    print(f"Payments ARR at risk: ${arr_at_risk_by_team['Payments']:,.0f}")
    print(f"Security average approval delay: {avg_approval_delay.get('Security', 0):.1f} hours")
    print(f"Highest customer ARR exposure: {max(customer_risk, key=customer_risk.get)}")


if __name__ == "__main__":
    main()
