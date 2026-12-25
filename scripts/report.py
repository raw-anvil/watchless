"""Render agent-reviewed chapters as safe, portable HTML and Markdown."""

import html
import json
import math
import re
import zipfile
from urllib.parse import quote, urlsplit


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
        return url.split("#")[0] + ("&" if "?" in url else "?") + f"t={int(t)}s"
    if parsed.hostname == "vimeo.com" or parsed.path.lower().endswith(
        (".mp4", ".webm", ".mov")
    ):
        return url.split("#")[0] + f"#t={int(t)}"
    return url


def esc(s):
    return html.escape(str(s), quote=True)


def md(s):
    return re.sub(
        r"([\\`*_{}\[\]()#!|>~])",
        r"\\\1",
        str(s).replace("&", "&amp;").replace("<", "&lt;").replace("\n", " "),
    )


def render(out):
    def load(name):
        return json.loads((out / name).read_text(encoding="utf-8"))

    meta = load("evidence.json")
    transcript = load("transcript.json")
    doc = load("chapters.json")
    chapters = doc["chapters"]
    if not chapters or chapters[0]["start"] != 0:
        raise ValueError("First chapter must start at 0")
    frames = {f["id"]: f for f in meta["frames"]}
    lang = doc.get("lang", "en")
    label = {"ko": "음성 전사", "ja": "文字起こし", "en": "Transcript"}.get(
        lang, "Transcript"
    )
    title = doc["title"]
    intro = doc["summary"]
    if not title.strip() or not intro.strip():
        raise ValueError("Provide title and summary")
    duration = meta["duration"]
    src = meta["source"]
    selected = set()
    html_sections = []
    nav = []
    lines = ["# " + md(title), "", md(intro), ""]
    for i, c in enumerate(chapters, 1):
        start = c["start"]
        end = chapters[i]["start"] if i < len(chapters) else duration
        if not 0 <= start < end <= duration or not math.isfinite(end):
            raise ValueError("Chapter times must increase within duration")
        name = c["title"]
        body = c["summary"]
        if not name.strip() or not body.strip():
            raise ValueError("Missing summary")
        at = stamp(start)
        dest = link(src, start)
        time = f'<a href="{esc(dest)}">{at} ↗</a>' if dest else at
        safe = quote(dest, safe=":/?=&%#") if dest else ""
        lines += ["## " + (f"[{at}]({safe})" if dest else at) + " · " + md(name), ""]
        figure = ""
        if c["frame"] is not None:
            f = frames.get(c["frame"])
            if not f or not start <= f["time"] < end:
                raise ValueError(f"Chapter {i}: frame outside chapter")
            img = f["file"]
            if (
                not re.fullmatch(r"assets/[0-9]+\.webp", img)
                or not (out / img).is_file()
            ):
                raise ValueError("Missing image")
            selected.add(img)
            caption = c["caption"].strip()
            if not caption:
                raise ValueError("Describe visible evidence")
            figure = f'<figure><a href="{img}"><img loading="lazy" alt="{esc(caption)}" src="{img}"></a><figcaption>{stamp(f["time"])} · {esc(caption)}</figcaption></figure>'
            lines += [
                f"![{md(caption)}]({img})",
                "",
                stamp(f["time"]) + " · " + md(caption),
                "",
            ]
        parts = [
            s
            for s in transcript
            if start <= s["start"] < end or i == len(chapters) and s["start"] >= end
        ]
        text = "".join(
            f"<p><time>{stamp(s['start'])}</time> {esc(s['text'])}</p>" for s in parts
        )
        details = (
            f"<details><summary>{label}</summary>{text}</details>" if parts else ""
        )
        nav.append(f'<a href="#c{i}"><time>{at}</time> {esc(name)}</a>')
        html_sections.append(
            f'<section id="c{i}"><time>{time}</time><h2>{esc(name)}</h2>{figure}<p>{esc(body)}</p>{details}</section>'
        )
        lines += [md(body), ""]
        if parts:
            lines += (
                ["<details><summary>" + label + "</summary>", ""]
                + [stamp(s["start"]) + " " + md(s["text"]) + "\n" for s in parts]
                + ["</details>", ""]
            )
    style = """
    *{box-sizing:border-box}body{margin:auto;padding:5vw 4vw;max-width:1180px;background:#faf9f5;color:#172e32;font:17px/1.72 system-ui,sans-serif;overflow-wrap:anywhere}
    header{max-width:810px;margin:0 0 3rem}h1,h2{letter-spacing:-.035em;line-height:1.25;text-wrap:balance}h1{font-size:clamp(32px,5vw,54px);margin:16px 0}h2{margin:.5em 0 1em}
    time,small{font:600 13px ui-monospace,monospace;color:#16665b}small{letter-spacing:.12em}
    a{color:#16665b;text-underline-offset:4px}main{display:grid;grid-template-columns:24% 1fr;gap:5%}
    nav{position:sticky;top:20px;max-height:90vh;overflow:auto;align-self:start}
    nav a{display:block;text-decoration:none;border-top:1px solid #bdccc6;padding:12px 0;font-size:15px}nav time{display:block}
    section{padding:18px 0 36px;border-top:1px solid #9eb4ac;scroll-margin:12px}
    figure{margin:0}img{width:100%;max-height:72vh;object-fit:contain;background:#152731;border-radius:8px}
    figcaption,details{font-size:14px;color:#50635f}p{white-space:pre-line}summary{cursor:pointer;color:#16665b}
    @media(max-width:760px){main{display:block}nav{position:static;margin-bottom:32px}body{padding:28px 5vw}}
    """
    page = f'<!doctype html><html lang="{esc(lang)}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{style}</style><body><header><small>WATCHLESS　/　{stamp(duration)}　/　{len(chapters):02}</small><h1>{esc(title)}</h1><p>{esc(intro)}</p></header><main><nav>{"".join(nav)}</nav><div>{"".join(html_sections)}</div></main></body></html>'
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")

    # Only deliver reviewed frames, never the full candidate directory.
    with zipfile.ZipFile(out / "notes.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in ["index.html", "README.md", *sorted(selected)]:
            archive.write(out / name, name)
