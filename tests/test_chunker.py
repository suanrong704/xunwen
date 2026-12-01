import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import (
    CHUNK_MAX_CHARS,
    CHUNK_MIN_CHARS,
    CHUNK_OVERLAP_CHARS,
)
from backend.services.chunker import build_chunks
from backend.services.parsed import ParsedBuilder


def repeated_sentences(prefix: str, count: int) -> str:
    return "".join(
        f"{prefix}第{index:02d}句说明研究方法、证据边界和具体步骤。"
        for index in range(count)
    )


class ChunkerTest(unittest.TestCase):
    def test_page_and_section_are_hard_boundaries(self):
        builder = ParsedBuilder()
        builder.heading("甲组", 1)
        builder.text(repeated_sentences("甲组", 12), 1, "甲组")
        builder.heading("乙组", 1)
        builder.text(repeated_sentences("乙组", 24), 1, "乙组")
        builder.heading("乙组", 2)
        builder.text(repeated_sentences("乙组续", 24), 2, "乙组")
        parsed = builder.finish(2, [])

        chunks = build_chunks(parsed)

        self.assertTrue(chunks)
        self.assertTrue(all(chunk.page_no in {1, 2} for chunk in chunks))
        self.assertTrue(
            all(
                chunk.section in {"甲组", "乙组"}
                for chunk in chunks
            )
        )
        for chunk in chunks:
            self.assertEqual(
                parsed.markdown[chunk.char_start : chunk.char_end],
                chunk.text,
            )
            self.assertLess(chunk.char_start, chunk.char_end)
            self.assertLessEqual(len(chunk.text), CHUNK_MAX_CHARS)

    def test_short_structural_block_is_independent_and_recorded(self):
        builder = ParsedBuilder()
        builder.heading("短节", 1)
        builder.text("这是一个不足最小长度的短句。", 1, "短节")
        builder.heading("长节", 1)
        builder.text(repeated_sentences("长节", 24), 1, "长节")
        parsed = builder.finish(1, [])

        chunks = build_chunks(parsed)

        short = [chunk for chunk in chunks if chunk.section == "短节"]
        self.assertEqual(len(short), 1)
        self.assertLess(len(short[0].text), CHUNK_MIN_CHARS)
        self.assertTrue(short[0].short_chunk)
        self.assertIn("short_chunk", parsed.warnings)

    def test_overlap_stays_inside_one_section(self):
        builder = ParsedBuilder()
        builder.heading("长节", 1)
        builder.text(repeated_sentences("长节", 60), 1, "长节")
        parsed = builder.finish(1, [])

        chunks = build_chunks(parsed)

        self.assertGreaterEqual(len(chunks), 2)
        overlaps = 0
        for previous, following in zip(chunks, chunks[1:]):
            self.assertGreaterEqual(following.char_start, previous.char_start)
            self.assertLess(following.char_start, following.char_end)
            if following.char_start < previous.char_end:
                overlaps += 1
                overlap_chars = previous.char_end - following.char_start
                self.assertLessEqual(overlap_chars, CHUNK_OVERLAP_CHARS)
                self.assertEqual(
                    previous.text[-overlap_chars:],
                    following.text[:overlap_chars],
                )
        self.assertGreater(overlaps, 0)

    def test_large_table_splits_on_complete_rows(self):
        builder = ParsedBuilder()
        builder.heading("表格", 1)
        rows = [["编号", "说明", "证据"]]
        rows.extend(
            [
                [
                    f"R{index:03d}",
                    f"第{index:03d}行完整表格内容用于验证按行组切分。",
                    f"证据-{index:03d}",
                ]
                for index in range(80)
            ]
        )
        builder.table(rows, 1, "表格")
        parsed = builder.finish(1, [])

        chunks = build_chunks(parsed)
        table_chunks = [chunk for chunk in chunks if chunk.text.startswith("|")]

        self.assertGreaterEqual(len(table_chunks), 2)
        for chunk in table_chunks:
            self.assertEqual(
                parsed.markdown[chunk.char_start : chunk.char_end],
                chunk.text,
            )
            self.assertTrue(
                all(
                    line.startswith("|") and line.endswith("|")
                    for line in chunk.text.splitlines()
                    if line
                )
            )

    def test_small_table_joins_same_section_text(self):
        builder = ParsedBuilder()
        builder.heading("评分", 1)
        builder.text(repeated_sentences("评分规则", 10), 1, "评分")
        builder.table(
            [
                ["考核项", "权重"],
                ["实验报告", "30%"],
            ],
            1,
            "评分",
        )
        parsed = builder.finish(1, [])

        chunks = build_chunks(parsed)
        table_chunks = [
            chunk for chunk in chunks if "| 考核项 | 权重 |" in chunk.text
        ]

        self.assertEqual(len(table_chunks), 1)
        self.assertIn("评分规则第00句", table_chunks[0].text)
        self.assertIn("| 实验报告 | 30% |", table_chunks[0].text)
        self.assertLessEqual(len(table_chunks[0].text), CHUNK_MAX_CHARS)
        self.assertEqual(
            parsed.markdown[
                table_chunks[0].char_start : table_chunks[0].char_end
            ],
            table_chunks[0].text,
        )


if __name__ == "__main__":
    unittest.main()
