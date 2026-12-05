import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import pptx
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import utc_now
from backend.config import Settings
from backend.db import connect, migrate
from backend.services.parse_queue import process_document_job
from backend.services.parsed import read_parsed


class EmptyTokenFormatsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.settings = replace(
            Settings.load(self.root / ".env"),
            data_dir=self.root,
            db_path=self.root / "formats.db",
            jwt_secret="",
        )
        migrate(self.settings.db_path)
        self.now = utc_now()
        conn = connect(self.settings.db_path)
        try:
            conn.execute(
                "INSERT INTO tenants(id,name,plan,status,created_at) "
                "VALUES('t','个人空间','free','active',?)",
                (self.now,),
            )
            conn.execute(
                "INSERT INTO users(id,tenant_id,email,password_hash,role,created_at) "
                "VALUES('u','t','u@example.com','x','owner',?)",
                (self.now,),
            )
            conn.execute(
                "INSERT INTO workspaces(id,tenant_id,name,scenario,created_at) "
                "VALUES('w','t','格式回归','study',?)",
                (self.now,),
            )
            conn.commit()
        finally:
            conn.close()

    def tearDown(self):
        self.temp.cleanup()

    def _add_job(self, document_id: str, filename: str, content: bytes) -> None:
        suffix = Path(filename).suffix
        relative_path = f"w/{document_id}{suffix}"
        source = self.settings.data_dir / "files" / relative_path
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(content)
        conn = connect(self.settings.db_path)
        try:
            conn.execute(
                """
                INSERT INTO documents(
                    id, workspace_id, filename, mime, size, path, status,
                    page_count, err, created_at
                ) VALUES (?, 'w', ?, 'application/octet-stream', ?, ?,
                          'pending', 0, NULL, ?)
                """,
                (
                    document_id,
                    filename,
                    len(content),
                    relative_path,
                    self.now,
                ),
            )
            conn.execute(
                """
                INSERT INTO jobs(
                    id, workspace_id, document_id, status, progress, created_at
                ) VALUES (?, 'w', ?, 'pending', 0, ?)
                """,
                (f"job-{document_id}", document_id, self.now),
            )
            conn.commit()
        finally:
            conn.close()

    def _run(
        self,
        document_id: str,
        expected_skip_logs: int = 0,
    ) -> tuple[tuple, list[tuple], list[str]]:
        if expected_skip_logs:
            with self.assertLogs(
                "backend.services.parse_queue",
                level="WARNING",
            ) as logs:
                process_document_job(f"job-{document_id}", self.settings)
            self.assertEqual(len(logs.records), expected_skip_logs)
            self.assertNotIn("……", logs.output[0])
        else:
            process_document_job(f"job-{document_id}", self.settings)
        conn = connect(self.settings.db_path)
        try:
            document = tuple(
                conn.execute(
                    "SELECT status, err FROM documents WHERE id=?",
                    (document_id,),
                ).fetchone()
            )
            chunks = [
                tuple(row)
                for row in conn.execute(
                    """
                    SELECT seq, page_no, text
                    FROM chunks
                    WHERE document_id=?
                    ORDER BY seq
                    """,
                    (document_id,),
                )
            ]
        finally:
            conn.close()
        parsed = read_parsed(
            self.settings.data_dir / "parsed",
            document_id,
        )
        return document, chunks, parsed.warnings

    def _mixed_pptx(self) -> bytes:
        presentation = pptx.Presentation()
        blank = presentation.slide_layouts[6]
        texts = [
            "第一页说明项目背景、研究方法和证据边界。",
            "……🙂👍🏽！？。",
            "第三页保留后续执行步骤和检查清单。",
        ]
        for text in texts:
            slide = presentation.slides.add_slide(blank)
            box = slide.shapes.add_textbox(
                Inches(1),
                Inches(1),
                Inches(6),
                Inches(2),
            )
            box.text_frame.text = text
        output = self.root / "mixed.pptx"
        presentation.save(output)
        return output.read_bytes()

    def test_real_txt_and_pptx_keep_valid_chunks_around_zero_tokens(self):
        self._add_job(
            "txt-valid",
            "mixed.txt",
            "有效正文：保留课程材料和索引证据。\n\n……！？。\n".encode("utf-8"),
        )
        self._add_job("pptx-mixed", "mixed.pptx", self._mixed_pptx())

        txt_document, txt_chunks, txt_warnings = self._run("txt-valid")
        pptx_document, pptx_chunks, pptx_warnings = self._run(
            "pptx-mixed",
            expected_skip_logs=1,
        )

        self.assertEqual(txt_document, ("ready", None))
        self.assertTrue(txt_chunks)
        self.assertNotIn("empty_text_chunk_skipped", txt_warnings)
        self.assertEqual(pptx_document, ("ready", None))
        self.assertEqual([row[0] for row in pptx_chunks], [1, 2])
        self.assertEqual([row[1] for row in pptx_chunks], [1, 3])
        self.assertIn("empty_text_chunk_skipped", pptx_warnings)

    def test_real_all_punctuation_txt_fails_as_empty_text(self):
        self._add_job(
            "txt-empty",
            "punctuation.txt",
            "……！？。\n\n——、；\n".encode("utf-8"),
        )

        document, chunks, warnings = self._run(
            "txt-empty",
            expected_skip_logs=1,
        )

        self.assertEqual(document, ("failed", "empty_text"))
        self.assertEqual(chunks, [])
        self.assertIn("empty_text_chunk_skipped", warnings)


if __name__ == "__main__":
    unittest.main()
