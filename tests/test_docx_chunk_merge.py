import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.chunker import build_chunks
from backend.services.parsed import ParsedBuilder


class DocxChunkMergeTest(unittest.TestCase):
    def _parsed(self):
        builder = ParsedBuilder()
        builder.heading("目标", 1)
        builder.text("短目标。", 1, "目标")
        builder.heading("读者", 1)
        builder.text("短读者。", 1, "读者")
        return builder.finish(1, [])

    def test_docx_short_sections_merge_when_enabled(self):
        parsed = self._parsed()

        chunks = build_chunks(parsed, merge_short_sections=True)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].section, "目标；读者")
        self.assertIn("短目标。", chunks[0].text)
        self.assertIn("短读者。", chunks[0].text)
        self.assertEqual(
            parsed.markdown[chunks[0].char_start : chunks[0].char_end],
            chunks[0].text,
        )
        self.assertTrue(chunks[0].short_chunk)

    def test_default_mode_keeps_sections_separate(self):
        parsed = self._parsed()

        chunks = build_chunks(parsed)

        self.assertEqual(len(chunks), 2)
        self.assertEqual([chunk.section for chunk in chunks], ["目标", "读者"])

    def test_merge_never_crosses_page_boundary(self):
        builder = ParsedBuilder()
        builder.heading("第一页", 1)
        builder.text("短内容。", 1, "第一页")
        builder.heading("第二页", 2)
        builder.text("另一页。", 2, "第二页")
        parsed = builder.finish(2, [])

        chunks = build_chunks(parsed, merge_short_sections=True)

        self.assertEqual(len(chunks), 2)
        self.assertEqual([chunk.page_no for chunk in chunks], [1, 2])


if __name__ == "__main__":
    unittest.main()
