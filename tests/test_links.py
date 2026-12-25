"""Resolve local Markdown and Pages links without requiring a network connection."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://raw-anvil.github.io/watchless/"
REPO = "https://github.com/raw-anvil/watchless"


def anchors(path):
    text = path.read_text(encoding="utf-8")
    identifiers = set(re.findall(r'\bid="([^"]+)"', text))
    for title in re.findall(r"^#+ (.+)$", text, re.MULTILINE):
        identifiers.add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))
    return identifiers


class DocumentationLinks(unittest.TestCase):
    def check_target(self, source, href):
        if href.startswith(SITE):
            href = "/" + href[len(SITE) :]
        elif href.startswith(REPO + "/blob/main/"):
            href = "/" + href.removeprefix(REPO + "/blob/main/")
        elif href.startswith(REPO + "#"):
            href = "/README.md" + href[len(REPO) :]
        url = urlsplit(href)
        if url.scheme:
            self.assertIn(url.scheme, {"https", "data"})
            return
        path = unquote(url.path)
        target = source if not path else source.parent / path
        if path.startswith("/"):
            target = ROOT / path.lstrip("/")
        if target.is_dir():
            target = target / "index.html"
        self.assertTrue(target.is_file(), f"Missing {target}")
        if url.fragment and target.suffix in {".md", ".html"}:
            self.assertIn(unquote(url.fragment), anchors(target))

    def test_public_links(self):
        for pattern in ("*.md", "docs/*.md", ".github/*.md", "examples/queue/*.md"):
            for source in ROOT.glob(pattern):
                for href in re.findall(
                    r"\]\(([^)]+)\)", source.read_text(encoding="utf-8")
                ):
                    with self.subTest(source=source.name, href=href):
                        self.check_target(source, href)
        for source in [ROOT / "index.html", *(ROOT / "examples/queue").glob("*.html")]:
            soup = BeautifulSoup(source.read_text(encoding="utf-8"), "html.parser")
            for node in soup.select(
                "[href], [src], [poster], meta[property='og:image']"
            ):
                for field in ("href", "src", "poster", "content"):
                    if field in node.attrs and not node[field].startswith("data:"):
                        with self.subTest(source=source.name, href=node[field]):
                            self.check_target(source, node[field])
