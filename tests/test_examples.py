"""Check the committed notes against the current renderer."""

import subprocess
import sys
import unittest
from pathlib import Path


class Examples(unittest.TestCase):
    def test_published_examples_are_current(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "refresh_examples.py"
        subprocess.run([sys.executable, str(script), "--check"], check=True)

    def test_demo_frames_match_recording(self):
        import json
        import tempfile

        from PIL import Image, ImageChops, ImageStat

        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        from visuals import frames

        demo = Path(__file__).resolve().parents[1] / "examples" / "queue"
        evidence = json.loads((demo / "evidence.json").read_text())
        with tempfile.TemporaryDirectory() as temp:
            selected, duration = frames(demo / "talk.mp4", Path(temp), 1)
            self.assertEqual(selected, evidence["frames"])
            self.assertAlmostEqual(duration, evidence["duration"], delta=0.1)
            for frame in selected:
                with (
                    Image.open(demo / frame["file"]) as expected,
                    Image.open(Path(temp) / frame["file"]) as actual,
                ):
                    diff = ImageChops.difference(expected, actual)
                    self.assertLess(max(ImageStat.Stat(diff).mean), 2)
