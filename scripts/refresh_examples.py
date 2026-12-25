"""Rebuild public examples with the production renderer and shared evidence."""

import argparse
import json
import re
from pathlib import Path
from shutil import copyfile, copytree
from tempfile import TemporaryDirectory

from report import md, render, stamp

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FOSDEM = ("mysql", "gcc", "cli")
DEMOS = ("queue", "d2-go", "coding", "interview", "walk", *FOSDEM)
SITE = "https://raw-anvil.github.io/watchless/"
SUFFIXES = ("", ".en")


def readme_preview(folder, suffix):
    """Build the clickable chapter table from the same recording and notes."""
    doc = json.loads((folder / "chapters.json").read_text(encoding="utf-8"))
    meta = json.loads((folder / "evidence.json").read_text(encoding="utf-8"))
    frames = {frame["id"]: frame for frame in meta["frames"]}
    url = f"{SITE}examples/d2-go/index{suffix}.html"
    headers, images, points = [], [], []
    for i, chapter in enumerate(doc["chapters"], 1):
        if not chapter.get("highlight"):
            continue
        frame = frames[chapter["frame"]]
        headers.append(f"{stamp(frame['time'])[3:]} · {md(chapter['title'])}")
        images.append(
            f"[![{md(chapter['caption'])}](examples/d2-go/{frame['file']})]({url}#c{i})"
        )
        points.append(md(chapter["highlight"]))
    rows = [headers, ["---"] * len(headers), images, points]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def build(folder, suffix, demo):
    copytree(demo / "assets", folder / "assets")
    for name in ("evidence.json", "transcript.json"):
        copyfile(demo / name, folder / name)
    copyfile(demo / f"chapters{suffix}.json", folder / "chapters.json")
    if demo.name == "d2-go":
        readme = EXAMPLES.parent / ("README.md" if suffix else "README.ko.md")
        start, end = "<!-- demo:start -->", "<!-- demo:end -->"
        before, rest = readme.read_text(encoding="utf-8").split(start)
        _, after = rest.split(end)
        preview = readme_preview(folder, suffix)
        updated = folder / "project.md"
        updated.write_text(
            f"{before}{start}\n{preview}\n{end}{after}", encoding="utf-8"
        )
        yield updated, readme
    render(folder, bundle=True)
    if demo.name in FOSDEM:
        source = json.loads((folder / "evidence.json").read_text())["source"]
        if not re.fullmatch(
            r"https://video\.fosdem\.org/2025/[a-z0-9_-]+/[a-z0-9_-]+\.mp4", source
        ):
            raise ValueError("Unexpected FOSDEM recording URL")
        license_url = "https://creativecommons.org/licenses/by/2.0/be/"
        label = "Video frames" if suffix else "발표 화면"
        page = folder / "index.html"
        credit = f'<p><a href="{source}">{label} · FOSDEM 2025</a> · <a href="{license_url}">CC BY 2.0 BE</a></p>'
        page.write_text(
            page.read_text(encoding="utf-8").replace(
                "</header>", credit + "</header>", 1
            ),
            encoding="utf-8",
        )
        notes = folder / "README.md"
        with notes.open("a", encoding="utf-8") as file:
            file.write(
                f"\n[{label} · FOSDEM 2025]({source}) · [CC BY 2.0 BE]({license_url})\n"
            )
    for stem, ext in (("index", "html"), ("README", "md")):
        yield folder / f"{stem}.{ext}", demo / f"{stem}{suffix}.{ext}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check HTML and Markdown without writing files",
    )
    args = parser.parse_args()
    for name in DEMOS:
        for suffix in SUFFIXES:
            with TemporaryDirectory() as temp:
                for source, target in build(Path(temp), suffix, EXAMPLES / name):
                    if not args.check:
                        copyfile(source, target)
                    elif (
                        not target.exists()
                        or source.read_bytes() != target.read_bytes()
                    ):
                        raise SystemExit(f"Out of date: {target}")


if __name__ == "__main__":
    main()
