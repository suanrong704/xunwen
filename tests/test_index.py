import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import utc_now
from backend.db import connect, migrate
from backend.services.chunker import ChunkDraft
from backend.services.index import (
    IndexInconsistencyError,
    mark_document_failed,
    remove_document_chunks,
    replace_document_chunks,
)


def chunk(text: str, start: int, page_no: int = 1, section: str = "") -> ChunkDraft:
    return ChunkDraft(
        text=text,
        page_no=page_no,
        section=section,
        char_start=start,
        char_end=start + len(text),
        tokens=0,
        short_chunk=False,
    )


class IndexTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "index.db"
        migrate(self.db_path)
        self.conn = connect(self.db_path)
        self.now = utc_now()
        self.conn.execute(
            "INSERT INTO tenants(id,name,plan,status,created_at) VALUES('t','个人空间','free','active',?)",
            (self.now,),
        )
        self.conn.execute(
            "INSERT INTO users(id,tenant_id,email,password_hash,role,created_at) VALUES('u','t','u@example.com','x','owner',?)",
            (self.now,),
        )
        self.conn.execute(
            "INSERT INTO workspaces(id,tenant_id,name,scenario,created_at) VALUES('w1','t','一','study',?)",
            (self.now,),
        )
        self.conn.execute(
            "INSERT INTO workspaces(id,tenant_id,name,scenario,created_at) VALUES('w2','t','二','study',?)",
            (self.now,),
        )
        self._add_document("w1", "d1", "j1")
        self._add_document("w1", "d2", "j2")
        self._add_document("w2", "d3", "j3")
        self.conn.commit()

    def tearDown(self):
        self.conn.close()
        self.temp.cleanup()

    def _add_document(self, workspace_id: str, document_id: str, job_id: str):
        self.conn.execute(
            """
            INSERT INTO documents(
                id, workspace_id, filename, mime, size, path, status,
                page_count, err, created_at
            ) VALUES (?, ?, ?, 'text/plain', 1, ?, 'chunking', 0, NULL, ?)
            """,
            (
                document_id,
                workspace_id,
                f"{document_id}.txt",
                f"{workspace_id}/{document_id}.txt",
                self.now,
            ),
        )
        self.conn.execute(
            """
            INSERT INTO jobs(
                id, workspace_id, document_id, status, progress, err, created_at
            ) VALUES (?, ?, ?, 'chunking', 60, NULL, ?)
            """,
            (job_id, workspace_id, document_id, self.now),
        )

    def _replace(self, document_id: str, chunks: list[ChunkDraft], pages: int = 1):
        replace_document_chunks(
            self.conn,
            document_id,
            chunks,
            pages,
            self.now,
        )

    def _assert_df_matches_chunks(self, workspace_id: str):
        expected: Counter[str] = Counter()
        rows = self.conn.execute(
            """
            SELECT f.text_tokens
            FROM chunks c
            JOIN chunks_fts f ON f.rowid = c.rowid
            WHERE c.workspace_id=?
            """,
            (workspace_id,),
        ).fetchall()
        for row in rows:
            expected.update(set(row["text_tokens"].split()))
        actual = {
            row["token"]: row["df"]
            for row in self.conn.execute(
                "SELECT token, df FROM token_df WHERE workspace_id=?",
                (workspace_id,),
            )
        }
        self.assertEqual(actual, dict(expected))

    def test_insert_ready_chunks_updates_only_workspace_df(self):
        self._replace(
            "d1",
            [
                chunk("alpha beta alpha", 0),
                chunk("beta gamma", 20),
            ],
            pages=4,
        )

        document = self.conn.execute(
            "SELECT status, page_count, err FROM documents WHERE id='d1'"
        ).fetchone()
        job = self.conn.execute(
            "SELECT status, progress, err FROM jobs WHERE id='j1'"
        ).fetchone()
        self.assertEqual(tuple(document), ("ready", 4, None))
        self.assertEqual(tuple(job), ("ready", 100, None))
        self.assertEqual(
            dict(
                self.conn.execute(
                    "SELECT token, df FROM token_df WHERE workspace_id='w1'"
                ).fetchall()
            ),
            {"alpha": 1, "beta": 2, "gamma": 1},
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM token_df WHERE workspace_id='w2'"
            ).fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_recut_replaces_old_tokens_before_adding_new(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])

        self._replace(
            "d1",
            [chunk("delta alpha", 100), chunk("delta epsilon", 130)],
            pages=2,
        )

        self.assertEqual(
            dict(
                self.conn.execute(
                    "SELECT token, df FROM token_df WHERE workspace_id='w1'"
                ).fetchall()
            ),
            {"alpha": 1, "delta": 2, "epsilon": 1},
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            2,
        )
        self._assert_df_matches_chunks("w1")

    def test_remove_chunks_deletes_fts_rows_and_zero_df_entries(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])

        remove_document_chunks(self.conn, "d1", self.now)

        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks_fts"
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM token_df WHERE workspace_id='w1'"
            ).fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_failed_status_removes_chunks_fts_and_df(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])

        mark_document_failed(self.conn, "d1", "parse_failed", self.now)

        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, err FROM documents WHERE id='d1'"
                ).fetchone()
            ),
            ("failed", "parse_failed"),
        )
        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, err FROM jobs WHERE id='j1'"
                ).fetchone()
            ),
            ("failed", "parse_failed"),
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_duplicate_removal_raises_without_corrupting_counts(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])
        remove_document_chunks(self.conn, "d1", self.now)

        with self.assertRaises(IndexInconsistencyError):
            remove_document_chunks(self.conn, "d1", self.now)

        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM token_df WHERE df < 0"
            ).fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_empty_chunks_marks_failed_without_index_rows(self):
        self._replace("d1", [], pages=3)

        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, page_count, err FROM documents WHERE id='d1'"
                ).fetchone()
            ),
            ("failed", 3, "empty_text"),
        )
        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, err FROM jobs WHERE id='j1'"
                ).fetchone()
            ),
            ("failed", "empty_text"),
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_zero_token_drafts_are_skipped_with_contiguous_sequences(self):
        result = replace_document_chunks(
            self.conn,
            "d1",
            [
                chunk("alpha beta", 0, page_no=1, section="第一节"),
                chunk("……！？。", 20, page_no=2, section="第二节"),
                chunk("gamma delta", 40, page_no=3, section="第三节"),
            ],
            3,
            self.now,
        )

        self.assertEqual(result.indexed_count, 2)
        self.assertEqual(result.skipped_count, 1)
        document = self.conn.execute(
            "SELECT status, page_count, err FROM documents WHERE id='d1'"
        ).fetchone()
        self.assertEqual(tuple(document), ("ready", 3, None))
        rows = self.conn.execute(
            """
            SELECT c.id, c.seq, c.page_no, c.section, f.text_tokens
            FROM chunks c
            JOIN chunks_fts f ON f.rowid=c.rowid
            WHERE c.document_id='d1'
            ORDER BY c.seq
            """
        ).fetchall()
        self.assertEqual(
            [tuple(row) for row in rows],
            [
                ("d1:1", 1, 1, "第一节", "alpha beta"),
                ("d1:2", 2, 3, "第三节", "gamma delta"),
            ],
        )
        self._assert_df_matches_chunks("w1")

    def test_all_zero_token_drafts_fail_empty_text_after_filtering(self):
        result = replace_document_chunks(
            self.conn,
            "d1",
            [
                chunk("……！？。", 0, page_no=1),
                chunk("   ", 10, page_no=2),
            ],
            2,
            self.now,
        )

        self.assertEqual(result.indexed_count, 0)
        self.assertEqual(result.skipped_count, 2)
        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, page_count, err FROM documents WHERE id='d1'"
                ).fetchone()
            ),
            ("failed", 2, "empty_text"),
        )
        self.assertEqual(
            tuple(
                self.conn.execute(
                    "SELECT status, err FROM jobs WHERE id='j1'"
                ).fetchone()
            ),
            ("failed", "empty_text"),
        )
        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM chunks_fts").fetchone()[0],
            0,
        )
        self._assert_df_matches_chunks("w1")

    def test_missing_fts_row_aborts_removal_before_chunks_are_deleted(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])
        first_rowid = self.conn.execute(
            "SELECT MIN(rowid) FROM chunks_fts"
        ).fetchone()[0]
        self.conn.execute("DELETE FROM chunks_fts WHERE rowid=?", (first_rowid,))
        self.conn.commit()

        with self.assertRaises(IndexInconsistencyError):
            remove_document_chunks(self.conn, "d1", self.now)

        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            2,
        )

    def test_token_df_underflow_aborts_removal_before_chunks_are_deleted(self):
        self._replace("d1", [chunk("alpha beta", 0), chunk("beta gamma", 20)])
        self.conn.execute(
            "DELETE FROM token_df WHERE workspace_id='w1' AND token='beta'"
        )
        self.conn.commit()

        with self.assertRaises(IndexInconsistencyError):
            remove_document_chunks(self.conn, "d1", self.now)

        self.assertEqual(
            self.conn.execute(
                "SELECT COUNT(*) FROM chunks WHERE document_id='d1'"
            ).fetchone()[0],
            2,
        )


if __name__ == "__main__":
    unittest.main()
