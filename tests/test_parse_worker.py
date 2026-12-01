import json
import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings
from backend.services.parse_queue import ParseExecutionError, run_parse_subprocess


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def settings_for(tmp: str) -> Settings:
    settings = Settings.load(Path(tmp) / ".env")
    return replace(
        settings,
        data_dir=Path(tmp),
        db_path=Path(tmp) / "test.db",
        jwt_secret="",
    )


class ParseWorkerTest(unittest.TestCase):
    def test_subprocess_supports_chinese_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "中文数据"
            source_dir = data_dir / "来源"
            source_dir.mkdir(parents=True)
            source = source_dir / "课程资料.pdf"
            shutil.copyfile(FIXTURES / "page7.pdf", source)
            output_dir = data_dir / "解析结果"
            settings = settings_for(tmp)
            run_parse_subprocess(
                settings,
                {
                    "doc_id": "中文文档",
                    "workspace_id": "工作区",
                    "source_path": str(source),
                    "extension": "pdf",
                    "output_dir": str(output_dir),
                },
            )
            markdown = (output_dir / "中文文档.md").read_text(encoding="utf-8")
            self.assertIn("第 7 页规则", markdown)

    def test_scanned_pdf_returns_ocr_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = settings_for(tmp)
            with self.assertRaises(ParseExecutionError) as raised:
                run_parse_subprocess(
                    settings,
                    {
                        "doc_id": "scan",
                        "workspace_id": "ws",
                        "source_path": str(FIXTURES / "scanned-single.pdf"),
                        "extension": "pdf",
                        "output_dir": str(Path(tmp) / "parsed"),
                    },
                )
            self.assertEqual(raised.exception.code, "ocr_required")
            self.assertIn("需 OCR", raised.exception.message)

    def test_timeout_maps_to_parse_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = settings_for(tmp)
            with self.assertRaises(ParseExecutionError) as raised:
                run_parse_subprocess(
                    settings,
                    {
                        "doc_id": "timeout",
                        "workspace_id": "ws",
                        "source_path": str(FIXTURES / "page7.pdf"),
                        "extension": "pdf",
                        "output_dir": str(Path(tmp) / "parsed"),
                    },
                    timeout=0.001,
                )
            self.assertEqual(raised.exception.code, "parse_timeout")

    def test_subprocess_uses_utf8_and_no_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = settings_for(tmp)
            captured = {}

            def fake_run(command, **kwargs):
                captured.update(kwargs)
                return type("Result", (), {"returncode": 0})()

            with patch("backend.services.parse_queue.subprocess.run", fake_run):
                run_parse_subprocess(
                    settings,
                    {
                        "doc_id": "doc",
                        "workspace_id": "ws",
                        "source_path": "source.pdf",
                        "extension": "pdf",
                        "output_dir": "out",
                    },
                )
            self.assertEqual(captured["env"]["PYTHONUTF8"], "1")
            self.assertEqual(
                captured["creationflags"],
                getattr(__import__("subprocess"), "CREATE_NO_WINDOW", 0),
            )


if __name__ == "__main__":
    unittest.main()
