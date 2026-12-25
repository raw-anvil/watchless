import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import report
import watchless as w


class Sharing(unittest.TestCase):
    def test_export_is_separate_and_escaped(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            shutil.copytree(ROOT / "examples/queue", out, dirs_exist_ok=True)
            original = (out / "index.html").read_bytes()
            doc = w.load(out / "chapters.json")
            doc["chapters"][0]["insight"] = "<test> & check"
            w.save(out / "chapters.json", doc)
            w.save(out / "transcript.json", [{"start": 0, "text": "SECRET_SPEECH"}])
            report.render(out, share=True)
            html = (out / "share.html").read_text()
            self.assertIn("&lt;test&gt; &amp; check", html)
            self.assertIn("data:image/", html)
            self.assertNotIn("SECRET_SPEECH", html)
            self.assertNotIn("talk.mp4", html)
            self.assertEqual(original, (out / "index.html").read_bytes())
            report.render(out, bundle=True)
            self.assertIn("SECRET_SPEECH", (out / "index.html").read_text())
            self.assertIn("check", (out / "README.md").read_text())

    def test_empty_interpretation(self):
        with self.assertRaisesRegex(ValueError, "insight"):
            report.validate_notes({"insight": " "}, 1)
