import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import Settings


class ConfigTest(unittest.TestCase):
    def test_environment_overrides_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                "OPC_PORT": "8123",
                "OPC_DATA_DIR": tmp,
                "OPC_WATERMARK": "true",
            }
            with patch.dict(os.environ, env, clear=False):
                settings = Settings.load(Path(tmp) / ".env")
            self.assertEqual(settings.port, 8123)
            self.assertEqual(settings.data_dir, Path(tmp).resolve())
            self.assertEqual(settings.db_path, (Path(tmp) / "opc.db").resolve())
            self.assertTrue(settings.watermark)


if __name__ == "__main__":
    unittest.main()
