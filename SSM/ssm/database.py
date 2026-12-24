from contextlib import closing
import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS receipts (
    id INTEGER PRIMARY KEY,
    retailer TEXT NOT NULL,
    external_id TEXT,
    purchased_at TEXT NOT NULL,
    store_name TEXT,
    currency TEXT NOT NULL DEFAULT 'NOK',
    total_minor INTEGER NOT NULL,
    source_fingerprint TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (retailer, source_fingerprint)
);

CREATE INDEX IF NOT EXISTS idx_receipts_purchased_at
    ON receipts (purchased_at);
CREATE INDEX IF NOT EXISTS idx_receipts_retailer_purchased_at
    ON receipts (retailer, purchased_at);

CREATE TABLE IF NOT EXISTS receipt_lines (
    id INTEGER PRIMARY KEY,
    receipt_id INTEGER NOT NULL REFERENCES receipts(id) ON DELETE CASCADE,
    line_number INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    quantity REAL,
    unit_amount_minor INTEGER,
    total_amount_minor INTEGER NOT NULL,
    discount_minor INTEGER NOT NULL DEFAULT 0,
    category TEXT,
    UNIQUE (receipt_id, line_number)
);

CREATE INDEX IF NOT EXISTS idx_receipt_lines_product_name
    ON receipt_lines (product_name);
CREATE INDEX IF NOT EXISTS idx_receipt_lines_category
    ON receipt_lines (category);
"""


def connect(database_path: Path) -> sqlite3.Connection:
    """Open a database connection with foreign-key checks enabled."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: Path) -> None:
    """Create the database directory and schema if they do not exist."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(database_path)) as connection:
        with connection:
            connection.executescript(SCHEMA)


def get_counts(database_path: Path) -> tuple[int, int]:
    """Return the number of receipts and product lines stored."""
    with closing(connect(database_path)) as connection:
        receipt_count = connection.execute(
            "SELECT COUNT(*) FROM receipts"
        ).fetchone()[0]
        line_count = connection.execute(
            "SELECT COUNT(*) FROM receipt_lines"
        ).fetchone()[0]
    return receipt_count, line_count
