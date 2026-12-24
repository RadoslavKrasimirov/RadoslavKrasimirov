import argparse
from pathlib import Path

from ssm.database import get_counts, initialize_database


DEFAULT_DATABASE = Path(__file__).resolve().parents[1] / "data" / "ssm.sqlite3"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ssm",
        description="Local database for analyzing supermarket receipts.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DATABASE,
        help=f"SQLite database path (default: {DEFAULT_DATABASE})",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create the SQLite database")
    commands.add_parser("status", help="show the number of receipts and product lines")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "init":
        initialize_database(args.db)
        print(f"Database ready: {args.db}")
        return 0

    if not args.db.is_file():
        print(f"Database not found: {args.db}. Run 'init' first.")
        return 1

    receipt_count, line_count = get_counts(args.db)
    print(f"Receipts: {receipt_count}")
    print(f"Product lines: {line_count}")
    print(f"Database: {args.db}")
    return 0
