from __future__ import annotations

import os
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES = ["tickets", "incidents", "deployments", "approvals"]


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


def main() -> None:
    database = env("CLICKHOUSE_DATABASE", "opspulse")
    client = get_client()

    print("Resetting OpsPulse demo tables. This intentionally removes demo rows before a controlled reload.")
    for table in TABLES:
        client.command(f"TRUNCATE TABLE {database}.{table}")
        count = client.query(f"SELECT count() FROM {database}.{table}").result_rows[0][0]
        print(f"{database}.{table}: {count} rows")

    print("Reset complete. It is now safe to run scripts/load_to_clickhouse.py once.")


if __name__ == "__main__":
    main()
