#!/usr/bin/env python3
"""Fast WRDS extraction helper for short access windows.

Use this for a one-day WRDS pass when you need to quickly discover licensed
libraries/tables and export query results for model training.

Examples:
    python scripts/wrds_one_day_export.py --list-libraries
    python scripts/wrds_one_day_export.py --find-capitaliq
    python scripts/wrds_one_day_export.py --library comp --list-tables
    python scripts/wrds_one_day_export.py --library comp --table funda --describe
    python scripts/wrds_one_day_export.py --sql-file query.sql --output data/wrds_pull.parquet

Install:
    python -m pip install wrds pandas pyarrow
"""

from __future__ import annotations

import argparse
import getpass
import os
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd
import wrds


CAPITAL_IQ_HINTS = ("capital", "ciq", "capiq", "spg", "spgmi")


def connect(username: Optional[str]) -> wrds.Connection:
    """Connect to WRDS, prompting for credentials if needed."""
    username = username or os.getenv("WRDS_USERNAME")

    if username:
        return wrds.Connection(wrds_username=username)

    print("WRDS username was not supplied.")
    username = input("WRDS username: ").strip()
    if not username:
        raise SystemExit("Missing WRDS username.")

    return wrds.Connection(wrds_username=username)


def print_lines(values: Iterable[str]) -> None:
    """Print one value per line for easy copy/paste."""
    for value in values:
        print(value)


def find_capitaliq_libraries(db: wrds.Connection) -> None:
    """Print likely Capital IQ-related libraries available to this account."""
    libraries = db.list_libraries()
    matches = [
        library
        for library in libraries
        if any(hint in library.lower() for hint in CAPITAL_IQ_HINTS)
    ]

    if matches:
        print("Likely Capital IQ-related libraries:")
        print_lines(matches)
        return

    print("No obvious Capital IQ library names found.")
    print("Print all libraries with --list-libraries and check your WRDS docs/license.")


def describe_table(db: wrds.Connection, library: str, table: str) -> None:
    """Show WRDS table metadata and columns."""
    description = db.describe_table(library=library, table=table)
    print(description.to_string(index=False))


def read_sql(sql: Optional[str], sql_file: Optional[Path]) -> str:
    """Load SQL from an argument or file."""
    if sql:
        return sql

    if sql_file:
        return sql_file.read_text(encoding="utf-8")

    raise SystemExit("Provide --sql or --sql-file when exporting data.")


def add_limit(sql: str, limit: Optional[int]) -> str:
    """Append a LIMIT clause for previews when the query does not already have one."""
    if limit is None:
        return sql

    stripped = sql.strip().rstrip(";")
    if " limit " in f" {stripped.lower()} ":
        return stripped

    return f"{stripped}\nLIMIT {limit}"


def export_dataframe(df: pd.DataFrame, output: Path) -> None:
    """Export a DataFrame to Parquet or CSV based on the output suffix."""
    output.parent.mkdir(parents=True, exist_ok=True)

    suffix = output.suffix.lower()
    if suffix == ".parquet":
        try:
            df.to_parquet(output, index=False)
        except ImportError as exc:
            raise SystemExit(
                "Parquet export requires pyarrow or fastparquet. "
                "Install pyarrow or use an output path ending in .csv."
            ) from exc
    elif suffix == ".csv":
        df.to_csv(output, index=False)
    else:
        raise SystemExit("Output path must end in .parquet or .csv.")

    print(f"Exported {len(df):,} rows and {len(df.columns):,} columns to {output}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Discover and export WRDS data.")
    parser.add_argument("--username", help="WRDS username. Defaults to WRDS_USERNAME.")
    parser.add_argument("--list-libraries", action="store_true", help="List licensed libraries.")
    parser.add_argument(
        "--find-capitaliq",
        action="store_true",
        help="List likely Capital IQ-related libraries available to this account.",
    )
    parser.add_argument("--library", help="WRDS library/schema name, for example comp or crsp.")
    parser.add_argument("--list-tables", action="store_true", help="List tables in --library.")
    parser.add_argument("--table", help="Table name used with --describe.")
    parser.add_argument("--describe", action="store_true", help="Describe --library --table.")
    parser.add_argument("--sql", help="Raw SQL query to run.")
    parser.add_argument("--sql-file", type=Path, help="Path to a .sql file to run.")
    parser.add_argument("--limit", type=int, help="Optional row limit for query previews.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/wrds_export.parquet"),
        help="Export path ending in .parquet or .csv.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.username and not os.getenv("WRDS_USERNAME"):
        print("Tip: set WRDS_USERNAME to avoid typing your username every run.")

    with connect(args.username) as db:
        if args.list_libraries:
            print_lines(db.list_libraries())
            return

        if args.find_capitaliq:
            find_capitaliq_libraries(db)
            return

        if args.list_tables:
            if not args.library:
                raise SystemExit("--list-tables requires --library.")
            print_lines(db.list_tables(library=args.library))
            return

        if args.describe:
            if not args.library or not args.table:
                raise SystemExit("--describe requires --library and --table.")
            describe_table(db, args.library, args.table)
            return

        if args.sql or args.sql_file:
            sql = add_limit(read_sql(args.sql, args.sql_file), args.limit)
            print("Running WRDS query...")
            df = db.raw_sql(sql)
            export_dataframe(df, args.output)
            return

    print("No action selected. Run with --help to see available commands.")


if __name__ == "__main__":
    main()
