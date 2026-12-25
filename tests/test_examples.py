"""Check the committed notes against the current renderer."""

import json
import subprocess
import sys
import unittest
from pathlib import Path


class Examples(unittest.TestCase):
    def test_published_examples_are_current(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "refresh_examples.py"
        subprocess.run([sys.executable, str(script), "--check"], check=True)

    def test_talk_language_switch_keeps_chapter_links(self):
        demo = Path(__file__).resolve().parents[1] / "examples" / "d2-go"

        def timeline(name):
            chapters = json.loads((demo / name).read_text(encoding="utf-8"))["chapters"]
            self.assertTrue(any(c.get("highlight") for c in chapters))
            self.assertTrue(all(c["frame"] and c["points"] for c in chapters))
            return [
                (c["start"], c["frame"], bool(c.get("highlight"))) for c in chapters
            ]

        self.assertEqual(timeline("chapters.json"), timeline("chapters.en.json"))

    def test_illustrated_talks_match_in_both_languages(self):
        from bs4 import BeautifulSoup

        root = Path(__file__).resolve().parents[1]
        page = BeautifulSoup((root / "index.html").read_text(), "html.parser")
        cards = page.select("#talks a.recording")
        self.assertEqual(
            {Path(card["href"]).parent.name for card in cards}, {"mysql", "gcc", "cli"}
        )
        for card in cards:
            folder = (root / card["href"]).parent
            self.assertEqual(json.loads((folder / "transcript.json").read_text()), [])
            timelines = []
            for attr, lang, suffix in [
                ("href", "en", ".en"),
                ("data-ko-href", "ko", ""),
            ]:
                target = root / card[attr]
                self.assertEqual(target, folder / f"index{suffix}.html")
                expected = "https://raw-anvil.github.io/watchless/" + card[attr]
                for name in ("README.md", "README.ko.md"):
                    self.assertIn(expected, (root / name).read_text())
                doc = json.loads((folder / f"chapters{suffix}.json").read_text())
                self.assertEqual(doc["lang"], lang)
                timelines.append([(c["start"], c["frame"]) for c in doc["chapters"]])
                self.assertTrue(any(frame for _, frame in timelines[-1]))
            self.assertEqual(*timelines)

    def test_gallery_sources_match_notes(self):
        import av
        from bs4 import BeautifulSoup

        root = Path(__file__).resolve().parents[1]
        page = BeautifulSoup((root / "index.html").read_text(), "html.parser")
        samples = page.select("[data-sample]")
        self.assertGreaterEqual(len(samples), 3)
        for button in samples:
            sample = root / "examples" / button["data-sample"]
            with (
                self.subTest(sample=sample.name),
                av.open(str(sample / "talk.mp4")) as video,
            ):
                self.assertTrue(video.streams.audio and video.streams.video)
                duration = video.duration / av.time_base
                evidence = json.loads((sample / "evidence.json").read_text())
                self.assertAlmostEqual(duration, evidence["duration"], delta=0.2)
                cues = (sample / "talk.vtt").read_text().count("-->")
                for lang in ["", ".en"]:
                    doc = json.loads((sample / f"chapters{lang}.json").read_text())
                    self.assertEqual(len(doc["chapters"]), cues)
                    for chapter, frame in zip(
                        doc["chapters"], evidence["frames"], strict=True
                    ):
                        self.assertAlmostEqual(
                            chapter["start"], frame["time"], delta=0.5
                        )
                        self.assertEqual(chapter["frame"], frame["id"])

    def test_demo_frames_match_recording(self):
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
