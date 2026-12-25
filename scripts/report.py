"""Render agent-reviewed chapters as safe, portable HTML and Markdown."""

import base64
import html
import json
import math
import re
import sys
import zipfile
from itertools import pairwise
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


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_notes(chapter, number):
    points = chapter.get("points", [])
    if not isinstance(points, list) or any(not has_text(item) for item in points):
        raise ValueError(f"Chapter {number}: expected nonempty text in points")
    for field in ("summary", "highlight", "topic", "insight"):
        if field in chapter and not has_text(chapter[field]):
            raise ValueError(f"Chapter {number}: invalid {field}")
    if not has_text(chapter.get("title")) or not (points or chapter.get("summary")):
        raise ValueError(f"Chapter {number}: provide title and summary or points")


def highlights(chapters, offset):
    for i, chapter in enumerate(chapters, 1):
        if "highlight" in chapter:
            yield i, stamp(offset + chapter["start"]), chapter["highlight"]


def takeaway(doc, offset=0):
    """Resolve source-relative seconds to durable links after chapter edits."""
    if "takeaway" not in doc:
        return
    block = doc["takeaway"]
    if not isinstance(block, dict) or any(
        not has_text(block.get(k)) for k in ("limit", "check")
    ):
        raise ValueError("Provide takeaway.limit and takeaway.check")
    refs = block.get("starts")
    if (
        not isinstance(refs, list)
        or not refs
        or any(type(t) not in (int, float) for t in refs)
    ):
        raise ValueError("Provide takeaway.starts as chapter start seconds")
    by_start = {c["start"]: i for i, c in enumerate(doc["chapters"], 1)}
    if any(t not in by_start for t in refs) or len(set(refs)) != len(refs):
        raise ValueError("Use distinct existing chapter starts for takeaway.starts")
    labels = {
        "ko": ("해석할 때 주의할 점", "노트 작성자가 제안하는 확인 방법", "근거 장면"),
        "ja": ("解釈上の注意", "ノート作成者からの提案", "関連箇所"),
    }.get(doc.get("lang"), ("Limits", "Note author’s suggested check", "Evidence"))
    return (
        labels,
        block["limit"],
        block["check"],
        [(by_start[t], stamp(offset + t)) for t in refs],
    )


def validate(doc, meta, out):
    if (
        not isinstance(doc, dict)
        or not isinstance(doc.get("chapters"), list)
        or not doc["chapters"]
    ):
        raise ValueError("chapters.json must contain a nonempty chapters array")
    if not has_text(doc.get("title")) or not has_text(doc.get("summary")):
        raise ValueError("Provide title and summary")
    chapters = doc["chapters"]
    if not math.isfinite(meta["duration"]):
        raise ValueError("Expected finite video duration")
    previous = -1
    for n, chapter in enumerate(chapters, 1):
        if not isinstance(chapter, dict) or "start" not in chapter:
            raise ValueError(f"Chapter {n}: expected an object with a start time")
        start = chapter.get("start")
        if type(start) not in (int, float) or not previous < start < meta["duration"]:
            raise ValueError(f"Chapter {n}: start must increase within duration")
        if n == 1 and start != 0:
            raise ValueError("First chapter must start at 0")
        previous = start
        validate_notes(chapter, n)
        if "frame" not in chapter or (
            chapter["frame"] is not None and type(chapter["frame"]) is not int
        ):
            raise ValueError(f"Chapter {n}: frame must be an integer ID or null")

    frames = {f["id"]: f for f in meta["frames"]}
    ends = [c["start"] for c in chapters[1:]] + [meta["duration"]]
    for n, (c, end) in enumerate(zip(chapters, ends), 1):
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
        if not has_text(c.get("caption")):
            raise ValueError(f"Chapter {n}: provide a caption for the selected frame")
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


def figure(out, f, caption, offset, source):
    captured = offset + f["time"]
    dest = link(source, captured)
    at = f'<a href="{esc(dest)}">{stamp(captured)} ↗</a>' if dest else stamp(captured)
    data = base64.b64encode((out / f["file"]).read_bytes()).decode("ascii")
    return f"""<figure><label><input type="checkbox" aria-label="{esc(caption)}">
<img loading="lazy" alt="{esc(caption)}" src="data:image/webp;base64,{data}"></label>
<figcaption>{at} · {esc(caption)}</figcaption></figure>"""


def insight_label(doc):
    return {"ko": "노트 작성자의 해석", "ja": "ノート作成者の考察"}.get(
        doc.get("lang"), "Note author’s interpretation"
    )


def write_html(file, out, doc, meta, frames, groups):
    lang = doc.get("lang", "en")
    label = {"ko": "음성 전사", "ja": "文字起こし"}.get(lang, "Transcript")
    title = esc(doc["title"])
    chapters = doc["chapters"]
    offset = meta.get("offset", 0)
    css = Path(__file__).with_name("notes.css").read_text(encoding="utf-8")
    script = Path(__file__).with_name("reader.js").read_text(encoding="utf-8")
    brief, search = {
        "ko": ("30초 요약", "본문 검색"),
        "ja": ("30秒で読む", "検索"),
    }.get(lang, ("30-second brief", "Search notes"))
    file.write(f"""<!doctype html>
<html lang="{esc(lang)}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{title}</title><style>{css}</style></head>
<body><header><small>WATCHLESS　/　{stamp(meta["duration"])}　/　{len(chapters):02}</small>
<h1>{title}</h1><small>{brief}</small><p>{esc(doc["summary"])}</p>""")
    if review := takeaway(doc, offset):
        (limit_label, check_label, evidence_label), limit, check, refs = review
        links = " · ".join(f'<a href="#c{i}">{time}</a>' for i, time in refs)
        file.write(
            f'<aside class="insight"><strong>{limit_label}</strong><p>{esc(limit)}</p><strong>{check_label}</strong><p>{esc(check)}</p>{evidence_label} · {links}</aside>'
        )
    items = [
        f'<li><a href="#c{i}"><time>{at}</time><span>{esc(text)}</span></a></li>'
        for i, at, text in highlights(chapters, offset)
    ]
    if items:
        file.write('<ul class="highlights">' + "".join(items) + "</ul>")
    topics = [
        f'<a href="#c{i}">{esc(c["topic"])}</a>'
        for i, c in enumerate(chapters, 1)
        if "topic" in c
    ]
    if topics:
        file.write('<div class="topics">' + "".join(topics) + "</div>")
    file.write(
        f'</header><main><nav><label hidden><input type="search" placeholder="{search}  /" aria-label="{search}"><span>J ↓  K ↑  Esc × <output></output></span></label>'
    )
    for i, c in enumerate(chapters, 1):
        file.write(
            f'<a href="#c{i}"><time>{stamp(offset + c["start"])}</time> {esc(c["title"])}</a>'
        )
    file.write("</nav><div>")
    for i, (c, segments) in enumerate(zip(chapters, groups), 1):
        t = offset + c["start"]
        dest = link(meta["source"], t)
        time = f'<a href="{esc(dest)}">{stamp(t)} ↗</a>' if dest else stamp(t)
        topic = f"<small>{esc(c['topic'])}</small><br>" if "topic" in c else ""
        file.write(
            f'<section id="c{i}">{topic}<time>{time}</time><h2>{esc(c["title"])}</h2>'
        )
        if c["frame"] is not None:
            file.write(
                figure(out, frames[c["frame"]], c["caption"], offset, meta["source"])
            )
        if "summary" in c:
            file.write(f"<p>{esc(c['summary'])}</p>")
        if c.get("points"):
            file.write("<ul>")
            for point in c["points"]:
                file.write(f"<li>{esc(point)}</li>")
            file.write("</ul>")
        if "insight" in c:
            file.write(
                f"<aside class='insight'><strong>{insight_label(doc)}</strong><p>{esc(c['insight'])}</p></aside>"
            )
        if segments:
            file.write(f"<details><summary>{label}</summary>")
            for s in segments:
                file.write(
                    f"<p><time>{stamp(offset + s['start'])}</time> {esc(s['text'])}</p>"
                )
            file.write("</details>")
        file.write("</section>")
    file.write(
        f"</div></main><script type='text/javascript'>{script}</script></body></html>"
    )


def write_bundle(out, doc, meta, frames, groups):
    lines = ["# " + md(doc["title"]), "", md(doc["summary"]), ""]
    selected = set()
    offset = meta.get("offset", 0)
    anchors = set()
    if review := takeaway(doc, offset):
        (limit_label, check_label, evidence_label), limit, check, refs = review
        anchors = {i for i, _ in refs}
        links = " · ".join(f"[{time}](#c{i})" for i, time in refs)
        lines += [
            f"**{limit_label}** {md(limit)}",
            "",
            f"**{check_label}** {md(check)}",
            "",
            f"{evidence_label} · {links}",
            "",
        ]
    for i, at, text in highlights(doc["chapters"], offset):
        lines.append(f"- [{at}](#c{i}) {md(text)}")
    if lines[-1]:
        lines.append("")
    for i, (c, segments) in enumerate(zip(doc["chapters"], groups), 1):
        if "topic" in c:
            lines += ["## " + md(c["topic"]), ""]
        if "highlight" in c or i in anchors:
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
        if "insight" in c:
            lines += [f"> **{insight_label(doc)}**", ">", "> " + md(c["insight"]), ""]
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


def review_spans(chapters, meta, groups):
    """Flag dense chapters for human/agent review, without imposing a chapter quota."""
    images = group_speech(chapters, [{"start": f["time"]} for f in meta["frames"]])
    ends = [c["start"] for c in chapters[1:]] + [meta["duration"]]
    for chapter, end, speech, shots in zip(chapters, ends, groups, images):
        # Count bursts of cuts as one cue, not one topic per candidate frame.
        cues = sum(b["start"] - a["start"] >= 12 for a, b in pairwise(shots))
        spoken = sum(len(s.get("text", "").strip()) for s in speech)
        if (cues >= 4 and spoken >= 350) or spoken >= 2400:
            yield f"{stamp(chapter['start'])}–{stamp(end)}: {cues} visual breaks, {spoken} transcript characters"


def render(out, bundle=False, *, share=False):
    def load(name):
        return json.loads((out / name).read_text(encoding="utf-8"))

    meta = load("evidence.json")
    doc = load("chapters.json")
    frames = validate(doc, meta, out)
    groups = group_speech(doc["chapters"], load("transcript.json"))
    for span in review_spans(doc["chapters"], meta, groups):
        print(f"Review for missed topics: {span}", file=sys.stderr)
    target = out / ("share.html" if share else "index.html")
    if share:
        meta = {**meta, "source": None}
        groups = [[] for _ in doc["chapters"]]
        print("Review screenshots and written notes before sharing.", file=sys.stderr)
    temp = target.with_suffix(".html.tmp")
    with temp.open("w", encoding="utf-8") as file:
        write_html(file, out, doc, meta, frames, groups)
    temp.replace(target)
    if bundle:
        write_bundle(out, doc, meta, frames, groups)
    print(target)
