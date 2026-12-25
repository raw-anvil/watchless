"""Rebuild public examples with the production renderer and shared evidence."""

import argparse
from pathlib import Path
from shutil import copyfile, copytree
from tempfile import TemporaryDirectory

from report import render

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
QUEUE = EXAMPLES / "queue"
SUFFIXES = ("", ".en")


def build(folder, suffix):
    copytree(QUEUE / "assets", folder / "assets")
    for name in ("evidence.json", "transcript.json"):
        copyfile(QUEUE / name, folder / name)
    copyfile(QUEUE / f"chapters{suffix}.json", folder / "chapters.json")
    render(folder, bundle=True)
    for stem, ext in (("index", "html"), ("README", "md")):
        yield folder / f"{stem}.{ext}", QUEUE / f"{stem}{suffix}.{ext}"


def screenshots():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1120, "height": 1080}, offline=True)
        for suffix in SUFFIXES:
            page.goto((QUEUE / f"index{suffix}.html").as_uri())
            page.evaluate("""async () => {
                await document.fonts.ready;
                await Promise.all([...document.images].map(image => {
                    image.loading = 'eager';
                    return image.decode();
                }));
            }""")
            page.screenshot(path=EXAMPLES / f"preview{suffix}.png")
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check HTML and Markdown without writing files",
    )
    args = parser.parse_args()
    for suffix in SUFFIXES:
        with TemporaryDirectory() as temp:
            for source, target in build(Path(temp), suffix):
                if not args.check:
                    copyfile(source, target)
                elif not target.exists() or source.read_bytes() != target.read_bytes():
                    raise SystemExit(f"Out of date: {target}")
    if not args.check:
        screenshots()


if __name__ == "__main__":
    main()
