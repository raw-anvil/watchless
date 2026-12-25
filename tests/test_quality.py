import json
import unittest
from pathlib import Path

from quality import score


class Quality(unittest.TestCase):
    def test_reference_moments(self):
        for suffix in ("", ".en"):
            f = (
                Path(__file__).resolve().parents[1]
                / f"examples/d2-go/chapters{suffix}.json"
            )
            chapters = json.loads(f.read_text())["chapters"]
            result = score(chapters)
            self.assertEqual(result["missed"], 0)
            self.assertGreaterEqual(result["within_15s"], 10)
            self.assertEqual(result["duplicate_rate"], 0)
            self.assertGreater(score(chapters[:5])["missed"], 0)
            self.assertGreater(score(chapters + chapters)["duplicate_rate"], 0)
