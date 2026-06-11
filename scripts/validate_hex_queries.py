from __future__ import annotations

import os
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUERIES_DIR = PROJECT_ROOT / "queries"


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


def format_value(value: object) -> str:
    if value is None:
        return "NULL"
    return str(value)


def main() -> None:
    client = get_client()
    query_files = sorted(QUERIES_DIR.glob("*.sql"))
    if not query_files:
        raise RuntimeError(f"No SQL files found in {QUERIES_DIR}")

    for query_file in query_files:
        sql = query_file.read_text(encoding="utf-8").strip().rstrip(";")
        if not sql:
            raise RuntimeError(f"Query file is empty: {query_file.name}")

        print(f"\n=== {query_file.name} ===")
        try:
            result = client.query(sql)
        except Exception as exc:
            raise RuntimeError(f"Query failed: {query_file.name}\n{exc}") from exc

        rows = result.result_rows
        print(f"Rows returned: {len(rows)}")
        print("Columns: " + " | ".join(result.column_names))
        for row in rows[:5]:
            print(" | ".join(format_value(value) for value in row))

    print("\nAll Hex queries passed.")


if __name__ == "__main__":
    main()
