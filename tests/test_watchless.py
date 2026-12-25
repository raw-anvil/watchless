import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import av
import report
import watchless as w
from discovery import discover, public_url, sources
from PIL import Image
from visuals import frames


class Watchless(unittest.TestCase):
    def test_partial_cache_is_not_reused(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            w.save(out / "evidence.json", {"key": "k", "frames": [{"file": "a.webp"}]})
            self.assertFalse(w.reusable(out, "other"))
            w.save(out / "transcript.json", [{"start": 0, "text": "hi"}])
            for name in ("timeline.txt", "a.webp", "sheet-001.jpg"):
                (out / name).write_bytes(b"data")
            self.assertTrue(w.reusable(out, "k"))
            for name in ("transcript.json", "timeline.txt", "a.webp", "sheet-001.jpg"):
                path = out / name
                data = path.read_bytes()
                path.unlink()
                with (
                    self.subTest(name=name),
                    self.assertRaisesRegex(ValueError, "new output directory"),
                ):
                    w.reusable(out, "k")
                path.write_bytes(data)
            (out / "transcript.json").write_text("[]")
            with self.assertRaisesRegex(ValueError, "Empty evidence"):
                w.reusable(out, "k")

    def test_collection(self):
        html = '<li>발표 영상: <a href="http://tv.naver.com/v/1">A</a><a href="https://youtu.be/test">B</a></li><video><source src="/next.mp4"></video>'
        self.assertEqual(
            discover(html, "https://d2.naver.com/news/123"),
            [
                ["https://youtu.be/test", "https://tv.naver.com/v/1"],
                ["https://d2.naver.com/next.mp4"],
            ],
        )

    def test_embeds(self):
        self.assertEqual(
            discover(
                '<iframe src="//player.vimeo.com/video/42"></iframe><a href="javascript:alert(1)">bad</a>',
                "https://example.org",
            ),
            [["https://player.vimeo.com/video/42"]],
        )

    def test_links(self):
        self.assertEqual(
            report.link("https://www.youtube.com/watch?v=x", 65.1),
            "https://www.youtube.com/watch?v=x&t=65s",
        )
        self.assertEqual(report.stamp(3723), "01:02:03")
        self.assertIsNone(public_url("https://example.org/clip.mp4?token=x"))
        with self.assertRaises(ValueError):
            report.link("javascript:alert(1)", 0)

    def test_chapter_links_replace_original_position(self):
        cases = [
            ("https://youtu.be/x?t=90&t=10", "https://youtu.be/x?t=5s"),
            ("https://youtu.be/x#?t=90", "https://youtu.be/x?t=5s"),
            (
                "https://www.youtube.com/watch?v=x&start=8&list=abc#t=4",
                "https://www.youtube.com/watch?v=x&list=abc&t=5s",
            ),
            (
                "https://www.youtube.com/embed/x?start=9",
                "https://www.youtube.com/embed/x?start=5",
            ),
            (
                "https://player.vimeo.com/video/42#t=90",
                "https://player.vimeo.com/video/42#t=5",
            ),
            ("https://example.org/watch?t=90", "https://example.org/watch?t=90"),
        ]
        for source, expected in cases:
            with self.subTest(source=source):
                self.assertEqual(report.link(source, 5.8), expected)
                self.assertEqual(report.link(expected, 5.8), expected)

    @staticmethod
    def make_slides(folder, colors, rate=4):
        video = folder / "fixture.mp4"
        with av.open(str(video), "w") as container:
            stream = container.add_stream("mpeg4", rate=rate)
            stream.width, stream.height = 320, 180
            for color in colors:
                slide = Image.new("RGB", (320, 180), color)
                slide.paste("white", (30, 30, 140, 70))
                for _ in range(rate):
                    for packet in stream.encode(av.VideoFrame.from_image(slide)):
                        container.mux(packet)
            for packet in stream.encode():
                container.mux(packet)
        return video

    def test_content_review_distinguishes_cuts_from_topics(self):
        chapters = [{"start": 0}, {"start": 120}, {"start": 240}]
        meta = {
            "duration": 360,
            "frames": [{"time": t} for t in [0, 2, 4, 6, 8, 120, 140, 160, 180, 200]],
        }
        groups = [[{"text": "x" * 500}], [{"text": "x" * 500}], [{"text": "x" * 2500}]]
        hints = list(report.review_spans(chapters, meta, groups))
        self.assertEqual([s[:8] for s in hints], ["00:02:00", "00:04:00"])
        self.assertFalse(list(report.review_spans(chapters, meta, [[], [], []])))

    def test_fast_slides(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            video = self.make_slides(folder, ["red", "blue", "green", "orange"])
            picks, _ = frames(video, folder, 0.5)
            self.assertEqual([int(p["time"]) for p in picks], [0, 1, 2, 3])

    def test_scene_change(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            video = self.make_slides(folder, ["red"] * 4 + ["blue"] * 4)
            picks, duration = frames(video, folder, 1)
            self.assertEqual(len(picks), 2)
            self.assertTrue(4 <= picks[1]["time"] <= 6)
            self.assertTrue((folder / "sheet-001.jpg").exists())
            self.assertAlmostEqual(duration, 8, places=1)

    def test_invalid_notes(self):
        for data in (
            {"points": "text"},
            {"points": [" "]},
            {"points": [1]},
            {"points": []},
            {"summary": "ok", "highlight": 1},
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                report.validate_notes({"title": "intro", **data}, 1)

    def test_invalid_agent_fields_report_chapter(self):
        demo = Path(__file__).resolve().parents[1] / "examples" / "queue"
        meta = w.load(demo / "evidence.json")
        for field, value in (
            ("frame", True),
            ("frame", []),
            ("frame", 1.0),
            ("caption", None),
            ("title", 1),
            ("start", False),
            ("start", "0"),
            ("start", float("nan")),
        ):
            doc = w.load(demo / "chapters.json")
            doc["chapters"][0][field] = value
            with (
                self.subTest(field=field, value=value),
                self.assertRaisesRegex(ValueError, "Chapter 1"),
            ):
                report.validate(doc, meta, demo)

    def test_render(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            w.save(
                p / "evidence.json",
                {
                    "source": None,
                    "duration": 12,
                    "frames": [{"id": 1, "file": "assets/0001.webp", "time": 6}],
                },
            )
            (p / "assets").mkdir()
            Image.new("RGB", (20, 20)).save(p / "assets/0001.webp")
            w.save(
                p / "transcript.json",
                [{"start": 6, "end": 8, "text": "<script>alert(1)</script>"}],
            )
            doc = {
                "title": "test",
                "summary": "overview",
                "chapters": [
                    {"start": 0, "frame": None, "summary": "first", "title": "intro"},
                    {
                        "start": 6,
                        "frame": 1,
                        "caption": "example",
                        "title": "second",
                        "summary": "second",
                    },
                ],
            }
            w.save(p / "chapters.json", doc)
            report.render(p, bundle=True)
            page = (p / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("<script>", page)
            self.assertIn("data:image/webp;base64,", page)
            self.assertIn("00:00:06", (p / "README.md").read_text(encoding="utf-8"))
            chapter = doc["chapters"][1]
            del chapter["summary"]
            chapter.update(points=["a < b", "c"], highlight="<script>")
            w.save(p / "chapters.json", doc)
            report.render(p, bundle=True)
            page = (p / "index.html").read_text()
            notes = (p / "README.md").read_text()
            self.assertIn("<li>a &lt; b</li><li>c</li>", page)
            self.assertIn('<a href="#c2"><time>', page)
            self.assertIn("&lt;script&gt;", page)
            self.assertIn("- a &lt; b\n- c", notes)
            self.assertIn("(#c2)", notes)
            self.assertIn('<a id="c2">', notes)
            doc["chapters"][1]["start"] = 8
            w.save(p / "chapters.json", doc)
            with self.assertRaisesRegex(ValueError, "outside chapter"):
                report.render(p, bundle=True)

    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            sources("file:///etc/example.mp4")
