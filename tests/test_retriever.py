import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import utc_now
from backend.db import connect, migrate
from backend.services.chunker import ChunkDraft
from backend.services.index import replace_document_chunks
from backend.services.retriever import evidence_state, search


def chunk(
    text: str,
    page_no: int,
    start: int,
    section: str = "",
) -> ChunkDraft:
    return ChunkDraft(
        text=text,
        page_no=page_no,
        section=section,
        char_start=start,
        char_end=start + len(text),
        tokens=0,
        short_chunk=False,
    )


class RetrieverTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "retriever.db"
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
        self._add_workspace("w1")

    def tearDown(self):
        self.conn.close()
        self.temp.cleanup()

    def _add_workspace(self, workspace_id: str):
        self.conn.execute(
            """
            INSERT INTO workspaces(id,tenant_id,name,scenario,created_at)
            VALUES(?,'t',?,'study',?)
            """,
            (workspace_id, workspace_id, self.now),
        )
        self.conn.commit()

    def _add_ready_document(
        self,
        workspace_id: str,
        document_id: str,
        filename: str,
        chunks: list[ChunkDraft],
    ):
        job_id = f"job-{document_id}"
        self.conn.execute(
            """
            INSERT INTO documents(
                id, workspace_id, filename, mime, size, path, status,
                page_count, err, created_at
            ) VALUES (?, ?, ?, 'text/plain', 1, ?, 'chunking', 1, NULL, ?)
            """,
            (
                document_id,
                workspace_id,
                filename,
                f"{workspace_id}/{document_id}.txt",
                self.now,
            ),
        )
        self.conn.execute(
            """
            INSERT INTO jobs(
                id, workspace_id, document_id, status, progress, created_at
            ) VALUES (?, ?, ?, 'chunking', 60, ?)
            """,
            (job_id, workspace_id, document_id, self.now),
        )
        self.conn.commit()
        replace_document_chunks(
            self.conn,
            document_id,
            chunks,
            1,
            self.now,
        )

    def test_page_seven_evidence_is_first(self):
        self._add_ready_document(
            "w1",
            "d-main",
            "guide.pdf",
            [
                chunk("alpha page7rule", 1, 0),
                chunk("page7rule target answer", 7, 20),
            ],
        )

        candidates = search(self.conn, "w1", "page7rule target", top_k=8)

        self.assertEqual(candidates[0].page_no, 7)
        self.assertEqual(evidence_state(candidates, "page7rule target"), "kb")

    def test_weak_match_is_none_under_both_thresholds(self):
        self._add_ready_document(
            "w1",
            "d-weak",
            "guide.pdf",
            [chunk("alpha only", 1, 0)],
        )

        candidates = search(self.conn, "w1", "alpha nonexistent", top_k=8)

        self.assertEqual(len(candidates), 1)
        self.assertLess(candidates[0].coverage_idf, 0.40)
        self.assertEqual(candidates[0].hits, 1)
        self.assertEqual(evidence_state(candidates, "alpha nonexistent"), "none")

    def test_incomplete_documents_are_never_returned(self):
        self._add_ready_document(
            "w1",
            "d-hidden",
            "hidden.pdf",
            [chunk("hiddenword secret", 1, 0)],
        )
        self.conn.execute(
            "UPDATE documents SET status='parsing' WHERE id='d-hidden'"
        )
        self.conn.execute(
            "UPDATE jobs SET status='parsing' WHERE document_id='d-hidden'"
        )
        self.conn.commit()

        candidates = search(self.conn, "w1", "hiddenword", top_k=8)

        self.assertEqual(candidates, [])
        self.assertEqual(evidence_state(candidates, "hiddenword"), "none")

    def test_equal_scores_use_document_name_and_page_order(self):
        for document_id, filename, page_no in (
            ("d-z", "zeta.txt", 1),
            ("d-a2", "alpha.txt", 2),
            ("d-a1", "alpha.txt", 1),
        ):
            self._add_ready_document(
                "w1",
                document_id,
                filename,
                [chunk("tieonly token", page_no, 0)],
            )

        candidates = search(self.conn, "w1", "tieonly token", top_k=8)

        self.assertEqual(
            [(item.document_name, item.page_no) for item in candidates],
            [
                ("alpha.txt", 1),
                ("alpha.txt", 2),
                ("zeta.txt", 1),
            ],
        )

    def test_idf_uses_only_the_requested_workspace(self):
        self._add_workspace("w2")
        self._add_ready_document(
            "w1",
            "d-w1",
            "w1.txt",
            [
                chunk("shared", 1, 0),
                chunk("unique", 1, 10),
            ],
        )
        self._add_ready_document(
            "w2",
            "d-w2",
            "w2.txt",
            [
                chunk("shared", 1, 0),
                chunk("unique shared", 1, 10),
                chunk("filler shared one", 1, 30),
                chunk("filler shared two", 1, 50),
            ],
        )

        w1_hit = next(
            item
            for item in search(self.conn, "w1", "shared unique", top_k=8)
            if item.text == "shared"
        )
        w2_hit = next(
            item
            for item in search(self.conn, "w2", "shared unique", top_k=8)
            if item.text == "shared"
        )

        self.assertAlmostEqual(w1_hit.coverage_idf, 0.5)
        self.assertAlmostEqual(w2_hit.coverage_idf, 1 / 2.9162907319, places=6)
        self.assertGreater(w1_hit.coverage_idf, w2_hit.coverage_idf)


if __name__ == "__main__":
    unittest.main()
