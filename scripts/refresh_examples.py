"""Rebuild public examples with the production renderer and shared evidence."""

import argparse
import json
from pathlib import Path
from shutil import copyfile, copytree
from tempfile import TemporaryDirectory

from report import md, render, stamp

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
QUEUE = EXAMPLES / "queue"
SUFFIXES = ("", ".en")


def readme_preview(folder, suffix):
    """Build the clickable chapter table from the same recording and notes."""
    doc = json.loads((folder / "chapters.json").read_text(encoding="utf-8"))
    meta = json.loads((folder / "evidence.json").read_text(encoding="utf-8"))
    frames = {frame["id"]: frame for frame in meta["frames"]}
    url = meta["source"].rsplit("/", 1)[0] + f"/index{suffix}.html"
    headers, images, points = [], [], []
    for i, chapter in enumerate(doc["chapters"], 1):
        frame = frames[chapter["frame"]]
        headers.append(f"{stamp(frame['time'])[3:]} · {md(chapter['title'])}")
        images.append(
            f"[![{md(chapter['caption'])}](examples/queue/{frame['file']})]({url}#c{i})"
        )
        points.append(
            md(
                chapter.get("highlight")
                or chapter.get("summary")
                or chapter["points"][-1]
            )
        )
    rows = [headers, ["---"] * len(headers), images, points]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def build(folder, suffix):
    copytree(QUEUE / "assets", folder / "assets")
    for name in ("evidence.json", "transcript.json"):
        copyfile(QUEUE / name, folder / name)
    copyfile(QUEUE / f"chapters{suffix}.json", folder / "chapters.json")
    readme = EXAMPLES.parent / ("README.md" if suffix else "README.ko.md")
    start, end = "<!-- demo:start -->", "<!-- demo:end -->"
    before, rest = readme.read_text(encoding="utf-8").split(start)
    _, after = rest.split(end)
    preview = readme_preview(folder, suffix)
    updated = folder / "project.md"
    updated.write_text(f"{before}{start}\n{preview}\n{end}{after}", encoding="utf-8")
    yield updated, readme
    render(folder, bundle=True)
    for stem, ext in (("index", "html"), ("README", "md")):
        yield folder / f"{stem}.{ext}", QUEUE / f"{stem}{suffix}.{ext}"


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


if __name__ == "__main__":
    main()
