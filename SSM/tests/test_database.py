from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path

from ssm.database import get_counts, initialize_database


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "nested" / "receipts.sqlite3"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_initialization_is_repeatable_and_starts_empty(self) -> None:
        initialize_database(self.database_path)
        initialize_database(self.database_path)

        self.assertEqual(get_counts(self.database_path), (0, 0))

    def test_receipt_lines_require_a_receipt_and_cascade_on_delete(self) -> None:
        initialize_database(self.database_path)
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute("PRAGMA foreign_keys = ON")
                with self.assertRaises(sqlite3.IntegrityError):
                    connection.execute(
                        """
                        INSERT INTO receipt_lines
                            (receipt_id, line_number, product_name, total_amount_minor)
                        VALUES (999, 1, 'Milk', 2490)
                        """
                    )

                connection.execute(
                    """
                    INSERT INTO receipts
                        (retailer, external_id, purchased_at, total_minor, source_fingerprint)
                    VALUES ('trumf', 'receipt-1', '2026-12-01T10:00:00', 2490, 'hash-1')
                    """
                )
                connection.execute(
                    """
                    INSERT INTO receipt_lines
                        (receipt_id, line_number, product_name, total_amount_minor)
                    VALUES (1, 1, 'Milk', 2490)
                    """
                )
                connection.execute("DELETE FROM receipts WHERE id = 1")

        self.assertEqual(get_counts(self.database_path), (0, 0))

    def test_receipt_fingerprint_is_unique_per_retailer(self) -> None:
        initialize_database(self.database_path)
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO receipts
                        (retailer, external_id, purchased_at, total_minor, source_fingerprint)
                    VALUES ('trumf', 'receipt-1', '2026-12-01', 2490, 'hash-1')
                    """
                )
                with self.assertRaises(sqlite3.IntegrityError):
                    connection.execute(
                        """
                        INSERT INTO receipts
                            (retailer, external_id, purchased_at, total_minor, source_fingerprint)
                        VALUES ('trumf', 'receipt-2', '2026-12-02', 3990, 'hash-1')
                        """
                    )


if __name__ == "__main__":
    unittest.main()
