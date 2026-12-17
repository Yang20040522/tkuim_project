import hashlib
import json
import re
import unittest
from pathlib import Path
from delivery_audit import scan_text
from delivery_schema_check import inspect

ROOT = Path(__file__).resolve().parents[1]

class DeliveryTests(unittest.TestCase):
    def test_all_schema_counts(self):
        result = inspect(ROOT / "delivery/database/mysql")
        self.assertEqual(result["counts"], dict(tables=29, columns=257, foreignKeys=34, checks=18, generatedColumns=2))

    def test_unchanged_originals_and_synthetic_fixtures(self):
        manifest = json.loads((ROOT / "delivery/SOURCE_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["datasetOrigin"], "SYNTHETIC_TEST_FIXTURES_ONLY")
        self.assertEqual(len(manifest["files"]), 11)
        for item in manifest["files"]:
            self.assertEqual(hashlib.sha256((ROOT/item["file"]).read_bytes()).hexdigest(), item["sha256"])

    def test_v4_increment_is_reviewable_and_preserves_v3(self):
        sql=(ROOT/"delivery/database/mysql/V006__body_review_v4_check.sql").read_text()
        self.assertIn("schema_version = 3 AND action_id = 'standing_knee_raise'",sql)
        self.assertIn("schema_version = 4",sql)
        self.assertEqual(len(re.findall(r"ALTER TABLE",sql)),1)
        self.assertNotRegex(sql, r"(?i)DROP TABLE|DELETE FROM|TRUNCATE")

    def test_no_account_seed(self):
        for path in (ROOT/"delivery/database/mysql").glob("*.sql"):
            self.assertNotRegex(path.read_text(encoding="utf-8-sig"),r"(?i)INSERT\s+INTO\s+users")

    def test_secret_detector_redacts_values(self):
        found=scan_text("appSign = '"+"f"*64+"'")
        self.assertEqual(found,[("literal_service_secret",1)])
        self.assertNotIn("f"*64,repr(found))

    def test_three_main_docs_local_links(self):
        for name in ["README.md","INSTALL.md","USER_GUIDE.md"]:
            content=(ROOT/name).read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)",content):
                if "://" not in link and not link.startswith("#"):
                    self.assertTrue((ROOT/link.split("#")[0]).exists(),name+": "+link)

if __name__ == "__main__":
    unittest.main()
