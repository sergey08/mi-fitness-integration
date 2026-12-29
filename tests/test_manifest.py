import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ManifestTest(unittest.TestCase):
    def test_manifest_domain_matches_folder(self):
        manifest = json.loads(
            (ROOT / "custom_components/mi_fitness_sergey08/manifest.json").read_text()
        )
        self.assertEqual(manifest["domain"], "mi_fitness_sergey08")
        self.assertTrue(manifest["version"])

    def test_hacs_zip_release(self):
        hacs = json.loads((ROOT / "hacs.json").read_text())
        self.assertTrue(hacs["zip_release"])
        self.assertTrue(hacs["hide_default_branch"])


if __name__ == "__main__":
    unittest.main()
