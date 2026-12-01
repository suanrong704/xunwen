import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.db import connect, migrate


class DatabaseTest(unittest.TestCase):
    def test_migration_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            self.assertEqual(migrate(db_path), 2)
            self.assertEqual(migrate(db_path), 2)
            conn = connect(db_path)
            try:
                version = conn.execute("PRAGMA user_version").fetchone()[0]
                self.assertEqual(version, 2)
                tables = {
                    row[0]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master "
                        "WHERE type IN ('table','view')"
                    )
                }
                self.assertIn("chunks", tables)
                self.assertIn("chunks_fts", tables)
                self.assertIn("token_df", tables)
                token_df_columns = [
                    row["name"]
                    for row in conn.execute("PRAGMA table_info(token_df)")
                ]
                self.assertEqual(
                    token_df_columns,
                    ["workspace_id", "token", "df", "updated_at"],
                )
            finally:
                conn.close()

    def test_migrate_releases_windows_file_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            self.assertEqual(migrate(db_path), 2)
            moved_path = Path(tmp) / "moved.db"
            db_path.rename(moved_path)
            self.assertTrue(moved_path.exists())


if __name__ == "__main__":
    unittest.main()
