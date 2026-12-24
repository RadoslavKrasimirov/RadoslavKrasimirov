import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_help_text_is_in_english(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "ssm", "--help"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Local database for analyzing supermarket receipts.", result.stdout)
        self.assertIn("create the SQLite database", result.stdout)

    def test_missing_database_message_is_in_english(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            database_path = Path(temp_dir) / "missing.sqlite3"
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "ssm",
                    "--db",
                    str(database_path),
                    "status",
                ],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(result.returncode, 1)
        self.assertIn("Database not found:", result.stdout)
        self.assertIn("Run 'init' first.", result.stdout)


if __name__ == "__main__":
    unittest.main()
