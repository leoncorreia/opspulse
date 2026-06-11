from __future__ import annotations

import os
from pathlib import Path

import clickhouse_connect
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUERIES_DIR = PROJECT_ROOT / "queries"


def get_client():
    load_dotenv(PROJECT_ROOT / ".env")
    return clickhouse_connect.get_client(
        host=os.environ["CLICKHOUSE_HOST"],
        port=int(os.getenv("CLICKHOUSE_PORT", "8443")),
        username=os.getenv("CLICKHOUSE_USER", "default"),
        password=os.environ["CLICKHOUSE_PASSWORD"],
        database=os.getenv("CLICKHOUSE_DATABASE", "opspulse"),
        secure=os.getenv("CLICKHOUSE_SECURE", "true").lower() in {"1", "true", "yes"},
    )


def print_result(name: str, columns: list[str], rows: list[tuple[object, ...]]) -> None:
    print(f"\n=== {name} ===")
    print(" | ".join(columns))
    for row in rows[:10]:
        print(" | ".join("" if value is None else str(value) for value in row))
    if not rows:
        print("(no rows)")


def main() -> None:
    client = get_client()
    query_files = sorted(QUERIES_DIR.glob("*.sql"))
    if not query_files:
        raise FileNotFoundError(f"No SQL files found in {QUERIES_DIR}")

    for query_file in query_files:
        sql = query_file.read_text(encoding="utf-8").strip().rstrip(";")
        result = client.query(sql)
        print_result(query_file.name, list(result.column_names), result.result_rows)

    print("\nAll queries ran successfully.")


if __name__ == "__main__":
    main()
