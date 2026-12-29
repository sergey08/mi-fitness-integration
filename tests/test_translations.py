import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TranslationsTest(unittest.TestCase):
    def test_audit(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/audit_translations.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
