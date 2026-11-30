import hashlib
import json
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LICENSES = ROOT / "web" / "licenses.json"
VENDOR_MANIFEST = ROOT / "web" / "vendor" / "manifest.json"


class LicenseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(LICENSES.read_text(encoding="utf-8"))
        cls.packages = {
            package["name"].casefold(): package
            for package in cls.data["packages"]
        }

    def test_project_metadata(self):
        project = self.data["project"]
        self.assertEqual(project["name"], "循文")
        self.assertEqual(project["license"], "Apache-2.0")
        self.assertEqual(
            project["source_url"],
            "https://github.com/suanrong704/xunwen",
        )
        generated_at = self.data["generated_at"].replace("Z", "+00:00")
        self.assertIsNotNone(datetime.fromisoformat(generated_at))

    def test_required_pdf_and_frontend_packages(self):
        for name in (
            "pdfplumber",
            "pypdfium2",
            "pdfminer.six",
            "pillow",
            "jieba",
            "@picocss/pico",
        ):
            self.assertIn(name.casefold(), self.packages)
        self.assertTrue(self.packages["pypdfium2"]["license_text"].strip())
        self.assertTrue(self.packages["@picocss/pico"]["license_text"].strip())

    def test_vendor_manifest_hashes_match_files(self):
        manifest = json.loads(VENDOR_MANIFEST.read_text(encoding="utf-8"))
        for package in manifest["packages"]:
            self.assertEqual(package["version"], "2.1.1")
            for item in package["files"]:
                path = ROOT / item["path"]
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(item["sha256"], digest)

    def test_notices_are_utf8_text(self):
        notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        self.assertNotIn("\x00", notices)

    def test_lock_versions_and_allowed_licenses(self):
        self.assertTrue(
            all(package["version_matches_lock"] for package in self.data["packages"])
        )
        blocked = ("AGPL", "GPL", "SSPL", "BUSL", "Commons Clause")
        for package in self.data["packages"]:
            license_name = package["license"].upper()
            self.assertFalse(
                any(term.upper() in license_name for term in blocked),
                f"{package['name']} uses blocked license {package['license']}",
            )


if __name__ == "__main__":
    unittest.main()
