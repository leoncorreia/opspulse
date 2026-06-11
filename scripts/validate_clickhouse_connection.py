from __future__ import annotations

import os
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES = ["tickets", "incidents", "deployments", "approvals", "customers", "team_capacity"]


def env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or value == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def get_client():
    load_dotenv(PROJECT_ROOT / ".env")
    return clickhouse_connect.get_client(
        host=env("CLICKHOUSE_HOST"),
        port=int(env("CLICKHOUSE_PORT", "8443")),
        username=env("CLICKHOUSE_USER"),
        password=env("CLICKHOUSE_PASSWORD"),
        database=env("CLICKHOUSE_DATABASE", "opspulse"),
        secure=True,
    )


def exists(client, sql: str, parameters: dict[str, str]) -> bool:
    return bool(client.query(sql, parameters=parameters).result_rows[0][0])


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    database = env("CLICKHOUSE_DATABASE", "opspulse")

    client = get_client()
    print("Connection works.")

    database_exists = exists(
        client,
        "SELECT count() FROM system.databases WHERE name = {database:String}",
        {"database": database},
    )
    if not database_exists:
        raise RuntimeError(f"Database does not exist: {database}")
    print(f"Database exists: {database}")

    for table in TABLES:
        table_exists = exists(
            client,
            """
            SELECT count()
            FROM system.tables
            WHERE database = {database:String}
              AND name = {table:String}
            """,
            {"database": database, "table": table},
        )
        if not table_exists:
            raise RuntimeError(f"Table does not exist: {database}.{table}")

        count = client.query(f"SELECT count() FROM {database}.{table}").result_rows[0][0]
        print(f"{database}.{table}: {count} rows")

    print("ClickHouse validation complete.")


if __name__ == "__main__":
    main()
