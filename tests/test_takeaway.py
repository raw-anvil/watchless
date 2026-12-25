import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import report


class TakeawayTests(unittest.TestCase):
    def setUp(self):
        self.block = {"limit": "Ongoing", "check": "Reconnect", "starts": [12, 0]}
        self.doc = {"chapters": [{"start": 0}, {"start": 12}], "takeaway": self.block}

    def test_keeps_evidence_order_and_offsets_only_labels(self):
        self.assertEqual(
            report.takeaway(self.doc, 30)[-1], [(2, "00:00:42"), (1, "00:00:30")]
        )

    def test_stale_duplicate_and_invalid_references(self):
        for refs in ([12, 12], [11], [False], ["0"], [], None):
            with self.subTest(refs=refs), self.assertRaisesRegex(ValueError, "starts"):
                self.block["starts"] = refs
                report.takeaway(self.doc)

    def test_rejects_partial_notes(self):
        for field in ("limit", "check"):
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(ValueError, "takeaway"),
            ):
                report.takeaway(dict(self.doc, takeaway={**self.block, field: " "}))
