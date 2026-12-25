import sys
from pathlib import Path
from unittest import TestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from discovery import browser_candidates, discover, provider
from report import group_speech


class SourceTests(TestCase):
    def test_unknown_player_and_formats(self):
        data = '<iframe data-src="/viewer/42"></iframe><video><source src="/x.webm"><source src="/x.mp4"></video>'
        self.assertEqual(
            discover(data, "https://studio.example.org/"),
            [
                ["https://studio.example.org/viewer/42"],
                [
                    "https://studio.example.org/x.webm",
                    "https://studio.example.org/x.mp4",
                ],
            ],
        )

    def test_cards_and_lazy(self):
        tags = '<meta property="og:video" content="v.mp4"><meta name="twitter:player" content="p"><div data-hls="x.m3u8"></div>'
        self.assertEqual(
            discover(tags, "https://test.example/path/"),
            [["https://test.example/path/" + s] for s in ["v.mp4", "p", "x.m3u8"]],
        )

    def test_structured_fallback(self):
        html = '<script type="application/ld+json">{"@graph":[{"@type":"VideoObject","contentUrl":"a.mpd","embedUrl":"viewer"}]}</script>'
        self.assertEqual(
            discover(html, "https://conf.example/"),
            [["https://conf.example/a.mpd", "https://conf.example/viewer"]],
        )

    def test_browser_keeps_mixed_players(self):
        file = "https://example.org/demo.mp4"
        player = "https://example.org/player"
        mirror = "https://example.org/demo.webm"
        stream = "https://example.org/live.m3u8"
        groups = [[player], [file, mirror], [player], [mirror]]
        self.assertEqual(
            browser_candidates(groups, {file: "media"}), [[file, mirror], [player]]
        )
        self.assertEqual(
            browser_candidates(
                groups, {stream: "manifest", "https://example.org/chunk": "media"}
            ),
            [[file, mirror], [stream], [player]],
        )

    def test_registry(self):
        for url in [
            "https://www.ted.com/talks/test_video",
            "https://vimeo.com/123456",
            "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        ]:
            self.assertTrue(provider(url))

    def test_transcript_boundary(self):
        parts = [{"start": 0}, {"start": 4}, {"start": 6}]
        self.assertEqual(
            group_speech([{"start": 0}, {"start": 4}], parts), [parts[:1], parts[1:]]
        )
