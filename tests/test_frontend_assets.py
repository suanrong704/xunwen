import json
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from backend.config import Settings
from backend.main import create_app


class FrontendAssetTest(unittest.TestCase):
    def test_home_i18n_and_safe_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings.load(Path(tmp) / ".env")
            settings = replace(
                settings,
                data_dir=Path(tmp),
                db_path=Path(tmp) / "frontend.db",
                jwt_secret="",
            )
            with TestClient(create_app(settings)) as client:
                home = client.get("/")
                zh = client.get("/i18n/zh.json")
                en = client.get("/i18n/en.json")

        self.assertEqual(home.status_code, 200)
        for element_id in (
            "workspace-list",
            "document-list",
            "upload-form",
            "question-form",
            "answer-state",
            "citation-list",
            "evidence-title",
            "evidence-meta",
            "evidence-text",
        ):
            self.assertIn(f'id="{element_id}"', home.text)
        self.assertEqual(zh.status_code, 200)
        self.assertEqual(en.status_code, 200)
        self.assertTrue(json.loads(zh.text))
        self.assertEqual(
            set(json.loads(en.text)),
            set(json.loads(zh.text)),
        )
        script = (ROOT / "app" / "web" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", script)


if __name__ == "__main__":
    unittest.main()
