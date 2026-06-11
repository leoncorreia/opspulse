from __future__ import annotations

import csv
import argparse
import math
import os
from datetime import datetime
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

TABLES = [
    ("tickets", DATA_DIR / "tickets.csv", {"created_at", "resolved_at", "sla_deadline"}),
    ("incidents", DATA_DIR / "incidents.csv", {"started_at", "resolved_at"}),
    ("deployments", DATA_DIR / "deployments.csv", {"deployed_at"}),
    ("approvals", DATA_DIR / "approvals.csv", {"requested_at", "approved_at"}),
    ("customers", DATA_DIR / "customers.csv", set()),
    ("team_capacity", DATA_DIR / "team_capacity.csv", set()),
]

NULL_MARKERS = {"", "nan", "NaN", "NULL", "null", r"\N"}


def env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or value == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def get_client():
    load_dotenv(PROJECT_ROOT / ".env")
    database = env("CLICKHOUSE_DATABASE", "opspulse")
    return clickhouse_connect.get_client(
        host=env("CLICKHOUSE_HOST"),
        port=int(env("CLICKHOUSE_PORT", "8443")),
        username=env("CLICKHOUSE_USER"),
        password=env("CLICKHOUSE_PASSWORD"),
        database=database,
        secure=True,
    )


def table_schema(client, database: str, table: str) -> list[tuple[str, str]]:
    rows = client.query(
        """
        SELECT
            name,
            type
        FROM system.columns
        WHERE database = {database:String}
          AND table = {table:String}
        ORDER BY position
        """,
        parameters={"database": database, "table": table},
    ).result_rows
    return [(row[0], row[1]) for row in rows]


def fail_if_columns_differ(database: str, table: str, csv_columns: list[str], ch_columns: list[str]) -> None:
    missing = [column for column in ch_columns if column not in csv_columns]
    extra = [column for column in csv_columns if column not in ch_columns]

    if csv_columns != ch_columns:
        raise RuntimeError(
            f"Column mismatch for {database}.{table}\n"
            f"CSV columns: {csv_columns}\n"
            f"ClickHouse table columns: {ch_columns}\n"
            f"Missing columns: {missing}\n"
            f"Extra columns: {extra}"
        )


def is_null(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return str(value).strip() in NULL_MARKERS


def parse_timestamp(value: object) -> datetime | None:
    if is_null(value):
        return None

    text = str(value).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S.%f"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass

    raise ValueError(f"Invalid timestamp value: {value!r}")


def base_type(clickhouse_type: str) -> str:
    if clickhouse_type.startswith("Nullable(") and clickhouse_type.endswith(")"):
        return clickhouse_type[len("Nullable("):-1]
    if clickhouse_type.startswith("LowCardinality(") and clickhouse_type.endswith(")"):
        return clickhouse_type[len("LowCardinality("):-1]
    return clickhouse_type


def parse_value(column: str, value: str, clickhouse_type: str, timestamp_columns: set[str]) -> object:
    if is_null(value):
        return None

    column_type = base_type(clickhouse_type)
    if column in timestamp_columns or column_type.startswith("DateTime"):
        return parse_timestamp(value)
    if column_type.startswith(("UInt", "Int")):
        return int(value)
    if column_type.startswith(("Float", "Decimal")):
        return float(value)
    return value


def read_rows(
    csv_path: Path,
    columns: list[str],
    column_types: dict[str, str],
    timestamp_columns: set[str],
) -> list[list[object]]:
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            rows.append(
                [
                    parse_value(column, row.get(column), column_types[column], timestamp_columns)
                    for column in columns
                ]
            )
    return rows


def load_table(client, database: str, table: str, csv_path: Path, timestamp_columns: set[str]) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with csv_path.open(newline="", encoding="utf-8") as handle:
        csv_columns = list(csv.DictReader(handle).fieldnames or [])

    ch_schema = table_schema(client, database, table)
    ch_columns = [column for column, _ in ch_schema]
    column_types = dict(ch_schema)
    print(f"\nLoading {csv_path.name} -> {database}.{table}")
    print(f"CSV columns:        {csv_columns}")
    print(f"ClickHouse columns: {ch_columns}")

    fail_if_columns_differ(database, table, csv_columns, ch_columns)

    rows = read_rows(csv_path, csv_columns, column_types, timestamp_columns)
    client.insert(f"{database}.{table}", rows, column_names=csv_columns)

    count = client.query(f"SELECT count() FROM {database}.{table}").result_rows[0][0]
    print(f"Inserted {len(rows)} rows. {database}.{table} now has {count} rows.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Insert OpsPulse CSV data into existing ClickHouse tables.")
    parser.add_argument(
        "--tables",
        nargs="+",
        choices=[table for table, _, _ in TABLES],
        help="Optional subset of tables to load. Use this for safe reference-table loads.",
    )
    args = parser.parse_args()

    load_dotenv(PROJECT_ROOT / ".env")
    database = env("CLICKHOUSE_DATABASE", "opspulse")
    client = get_client()
    print(f"Connected to ClickHouse database: {database}")

    for table, csv_path, timestamp_columns in TABLES:
        if args.tables and table not in args.tables:
            continue
        load_table(client, database, table, csv_path, timestamp_columns)

    print("\nLoad complete.")


if __name__ == "__main__":
    main()
