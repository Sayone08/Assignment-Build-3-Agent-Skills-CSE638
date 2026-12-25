#!/usr/bin/env python3
"""Read-only SQLite helper: show a schema or run one SELECT query."""
import argparse
import sqlite3
import sys
import time
from pathlib import Path

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
           33}  # 33 = recursive WITH query
TIMEOUT_SECONDS = 10


def fail(message):
    sys.exit(f"ERROR: {message}")


def connect(db_file):
    path = Path(db_file)
    if not path.is_file():
        fail(f"database not found: {db_file}")
    # mode=ro: SQLite itself refuses every write on this connection.
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        connection.execute("SELECT name FROM sqlite_master LIMIT 1")
    except sqlite3.DatabaseError as error:
        fail(f"not a readable SQLite database: {error}")
    return connection


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def schema(connection):
    objects = connection.execute(
        "SELECT type, name FROM sqlite_master "
        "WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    if not objects:
        print("The database has no tables.")
    for kind, name in objects:
        count = connection.execute(f"SELECT COUNT(*) FROM {quote(name)}").fetchone()[0]
        print(f"## {kind} {name} ({count} rows)")
        for _, column, col_type, not_null, _, primary in connection.execute(
                f"PRAGMA table_info({quote(name)})"):
            extra = " PRIMARY KEY" if primary else (" NOT NULL" if not_null else "")
            print(f"- {column} {col_type}{extra}")
        for row in connection.execute(f"PRAGMA foreign_key_list({quote(name)})"):
            print(f"- foreign key: {row[3]} -> {row[2]}.{row[4]}")
        print()


def cell(value):
    if value is None:
        return "NULL"
    if isinstance(value, float):
        return str(round(value, 6))  # do not hide small ratios such as 0.015
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def authorize(action, first, second, *_):
    if action == sqlite3.SQLITE_FUNCTION and (second or "").lower() == "load_extension":
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY


def query(connection, sql, limit):
    connection.set_authorizer(authorize)
    deadline = time.monotonic() + TIMEOUT_SECONDS
    connection.set_progress_handler(lambda: time.monotonic() > deadline, 10000)
    try:
        cursor = connection.execute(sql)  # refuses more than one statement
        if cursor.description is None:
            fail("blocked: only SELECT queries are allowed")
        rows = cursor.fetchmany(limit + 1)
    except (sqlite3.Error, sqlite3.Warning) as error:
        text = str(error)
        if "not authorized" in text or "readonly" in text:
            fail("blocked: only read-only SELECT queries are allowed")
        if "interrupted" in text:
            fail(f"query took longer than {TIMEOUT_SECONDS} seconds")
        fail(text)
    headers = [column[0] for column in cursor.description]
    print("| " + " | ".join(cell(h) for h in headers) + " |")
    print("|" + "---|" * len(headers))
    for row in rows[:limit]:
        print("| " + " | ".join(cell(v) for v in row) + " |")
    print()
    if len(rows) > limit:
        print(f"Result cut off: showing the first {limit} rows. More rows exist.")
    else:
        print(f"Rows returned: {len(rows)}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("schema").add_argument("db")
    run = commands.add_parser("query")
    run.add_argument("db")
    run.add_argument("sql")
    run.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    connection = connect(args.db)
    try:
        if args.command == "schema":
            schema(connection)
        else:
            query(connection, args.sql, max(1, args.limit))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
