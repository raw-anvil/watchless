"""Render agent-reviewed chapters as safe, portable HTML and Markdown."""

import base64
import html
import json
import math
import re
import zipfile
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlencode, urlsplit


def stamp(t):
    t = int(t)
    return f"{t // 3600:02}:{t // 60 % 60:02}:{t % 60:02}"


def link(url, t):
    if not url:
        return None
    parsed = urlsplit(url)
    if (
        parsed.scheme not in ("https", "http")
        or not parsed.hostname
        or parsed.username is not None
    ):
        raise ValueError("Unsafe source URL")
    if parsed.hostname in (
        "www.youtube.com",
        "youtube.com",
        "youtu.be",
        "m.youtube.com",
    ):
        params = [
            (key, value)
            for key, value in parse_qsl(parsed.query, keep_blank_values=True)
            if key not in {"t", "start", "time_continue"}
        ]
        if parsed.path.startswith("/embed/"):
            params.append(("start", str(int(t))))
        else:
            params.append(("t", f"{int(t)}s"))
        return parsed._replace(query=urlencode(params), fragment="").geturl()
    if parsed.hostname in {
        "vimeo.com",
        "www.vimeo.com",
        "player.vimeo.com",
    } or parsed.path.lower().endswith((".mp4", ".webm", ".mov")):
        return parsed._replace(fragment=f"t={int(t)}").geturl()
    return url


def esc(s):
    return html.escape(str(s), quote=True)


def md(s):
    return re.sub(
        r"([\\`*_{}\[\]()#!|>~])",
        r"\\\1",
        str(s).replace("&", "&amp;").replace("<", "&lt;").replace("\n", " "),
    )


def validate_notes(chapter, number):
    points = chapter.get("points", [])
    if not isinstance(points, list) or any(
        not isinstance(item, str) or not item.strip() for item in points
    ):
        raise ValueError(f"Chapter {number}: expected nonempty text in points")
    for field in ("summary", "highlight"):
        if field in chapter and (
            not isinstance(chapter[field], str) or not chapter[field].strip()
        ):
            raise ValueError(f"Chapter {number}: invalid {field}")
    if not chapter["title"].strip() or not (points or chapter.get("summary")):
        raise ValueError(f"Chapter {number}: provide title and summary or points")


def highlights(chapters, offset):
    for i, chapter in enumerate(chapters, 1):
        if "highlight" in chapter:
            yield i, stamp(offset + chapter["start"]), chapter["highlight"]


def validate(doc, meta, out):
    chapters = doc["chapters"]
    if not chapters or chapters[0]["start"] != 0:
        raise ValueError("First chapter must start at 0")
    if not doc["title"].strip() or not doc["summary"].strip():
        raise ValueError("Provide title and summary")
    frames = {f["id"]: f for f in meta["frames"]}
    ends = [c["start"] for c in chapters[1:]] + [meta["duration"]]
    for n, (c, end) in enumerate(zip(chapters, ends), 1):
        if not 0 <= c["start"] < end <= meta["duration"] or not math.isfinite(end):
            raise ValueError("Chapter times must increase within duration")
        validate_notes(c, n)
        if c["frame"] is None:
            continue
        f = frames.get(c["frame"])
        if not f or not c["start"] <= f["time"] < end:
            raise ValueError(f"Chapter {n}: frame outside chapter")
        path = out / f["file"]
        if (
            not re.fullmatch(r"assets/[0-9]+\.webp", f["file"])
            or not path.is_file()
            or not path.resolve().is_relative_to(out.resolve())
        ):
            raise ValueError("Missing image")
        if not c["caption"].strip():
            raise ValueError("Describe visible evidence")
    return frames


def group_speech(chapters, segments):
    """One forward pass over timestamped Whisper segments."""
    groups = [[] for _ in chapters]
    index = 0
    last = -1
    for s in segments:
        if s["start"] < last:
            raise ValueError("Expected chronological transcript")
        last = s["start"]
        while index + 1 < len(chapters) and last >= chapters[index + 1]["start"]:
            index += 1
        groups[index].append(s)
    return groups


def figure(out, f, caption, offset):
    data = base64.b64encode((out / f["file"]).read_bytes()).decode("ascii")
    return f"""<figure><label><input type="checkbox" aria-label="{esc(caption)}">
<img loading="lazy" alt="{esc(caption)}" src="data:image/webp;base64,{data}"></label>
<figcaption>{stamp(offset + f["time"])} · {esc(caption)}</figcaption></figure>"""


def write_html(file, out, doc, meta, frames, groups):
    lang = doc.get("lang", "en")
    label = {"ko": "음성 전사", "ja": "文字起こし"}.get(lang, "Transcript")
    title = esc(doc["title"])
    chapters = doc["chapters"]
    offset = meta.get("offset", 0)
    css = Path(__file__).with_name("notes.css").read_text(encoding="utf-8")
    file.write(f"""<!doctype html>
<html lang="{esc(lang)}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{title}</title><style>{css}</style></head>
<body><header><small>WATCHLESS　/　{stamp(meta["duration"])}　/　{len(chapters):02}</small>
<h1>{title}</h1><p>{esc(doc["summary"])}</p>""")
    items = [
        f'<li><a href="#c{i}"><time>{at}</time><span>{esc(text)}</span></a></li>'
        for i, at, text in highlights(chapters, offset)
    ]
    if items:
        file.write('<ul class="highlights">' + "".join(items) + "</ul>")
    file.write("</header><main><nav>")
    for i, c in enumerate(chapters, 1):
        file.write(
            f'<a href="#c{i}"><time>{stamp(offset + c["start"])}</time> {esc(c["title"])}</a>'
        )
    file.write("</nav><div>")
    for i, (c, segments) in enumerate(zip(chapters, groups), 1):
        t = offset + c["start"]
        dest = link(meta["source"], t)
        time = f'<a href="{esc(dest)}">{stamp(t)} ↗</a>' if dest else stamp(t)
        file.write(f'<section id="c{i}"><time>{time}</time><h2>{esc(c["title"])}</h2>')
        if c["frame"] is not None:
            file.write(figure(out, frames[c["frame"]], c["caption"], offset))
        if "summary" in c:
            file.write(f"<p>{esc(c['summary'])}</p>")
        if c.get("points"):
            file.write("<ul>")
            for point in c["points"]:
                file.write(f"<li>{esc(point)}</li>")
            file.write("</ul>")
        if segments:
            file.write(f"<details><summary>{label}</summary>")
            for s in segments:
                file.write(
                    f"<p><time>{stamp(offset + s['start'])}</time> {esc(s['text'])}</p>"
                )
            file.write("</details>")
        file.write("</section>")
    file.write("</div></main></body></html>")


def write_bundle(out, doc, meta, frames, groups):
    lines = ["# " + md(doc["title"]), "", md(doc["summary"]), ""]
    selected = set()
    offset = meta.get("offset", 0)
    for i, at, text in highlights(doc["chapters"], offset):
        lines.append(f"- [{at}](#c{i}) {md(text)}")
    if lines[-1]:
        lines.append("")
    for i, (c, segments) in enumerate(zip(doc["chapters"], groups), 1):
        if "highlight" in c:
            lines += [f'<a id="c{i}"></a>', ""]
        t = offset + c["start"]
        dest = link(meta["source"], t)
        safe = quote(dest, safe=":/?=&%#") if dest else ""
        at = stamp(t)
        lines += [
            "## " + (f"[{at}]({safe})" if safe else at) + " · " + md(c["title"]),
            "",
        ]
        if c["frame"] is not None:
            f = frames[c["frame"]]
            selected.add(f["file"])
            lines += [
                f"![{md(c['caption'])}]({f['file']})",
                "",
                stamp(offset + f["time"]) + " · " + md(c["caption"]),
                "",
            ]
        if "summary" in c:
            lines += [md(c["summary"]), ""]
        if c.get("points"):
            lines.extend("- " + md(point) for point in c["points"])
            lines.append("")
        if segments:
            label = {"ko": "음성 전사", "ja": "文字起こし"}.get(
                doc.get("lang"), "Transcript"
            )
            lines += ["<details><summary>" + label + "</summary>", ""]
            lines.extend(
                stamp(offset + s["start"]) + " " + md(s["text"]) + "\n"
                for s in segments
            )
            lines += ["</details>", ""]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")
    with zipfile.ZipFile(out / "notes.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in ["index.html", "README.md", *sorted(selected)]:
            archive.write(out / name, name)


def render(out, bundle=False):
    def load(name):
        return json.loads((out / name).read_text(encoding="utf-8"))

    meta = load("evidence.json")
    doc = load("chapters.json")
    frames = validate(doc, meta, out)
    groups = group_speech(doc["chapters"], load("transcript.json"))
    temp = out / "index.html.tmp"
    with temp.open("w", encoding="utf-8") as file:
        write_html(file, out, doc, meta, frames, groups)
    temp.replace(out / "index.html")
    if bundle:
        write_bundle(out, doc, meta, frames, groups)
    print(out / "index.html")
