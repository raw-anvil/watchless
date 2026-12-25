# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "yt-dlp[default]>=2025.6.30", "imageio-ffmpeg>=0.6", "pillow>=11",
#   "beautifulsoup4>=4.12", "av>=14", "numpy>=1.26",
#   "mlx-whisper>=0.4.2; sys_platform == 'darwin' and platform_machine == 'arm64'",
#   "faster-whisper>=1.1; sys_platform != 'darwin' or platform_machine != 'arm64'",
# ]
# ///
"""Local video evidence pipeline. The invoking agent authors the summaries."""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen

import av
import imageio_ffmpeg
import numpy as np
import yt_dlp
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw
from report import render, stamp


def save(p, data):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    tmp.replace(p)


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def web(url):
    return urlsplit(url).scheme in ("https", "http") and bool(urlsplit(url).hostname)


MEDIA = (".mp4", ".webm", ".mov", ".mkv", ".m3u8", ".m4v", ".mpd")


def public_url(url):
    parsed = urlsplit(url)
    if parsed.username is not None:
        return None
    if parsed.query and parsed.path.lower().endswith(MEDIA):
        return None
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))


def discover(html, base):
    """Return media candidates. Only D2's explicit same-list-item mirrors are grouped."""
    soup = BeautifulSoup(html, "html.parser")
    groups = {}
    seen = set()
    for el in soup.select(
        "a[href],iframe[src],iframe[data-src],video[src],video source[src]"
    ):
        u = urljoin(base, el.get("href") or el.get("data-src") or el.get("src"))
        if not web(u) or u in seen:
            continue
        host = urlsplit(u).hostname
        path = urlsplit(u).path
        yt = host in (
            "youtu.be",
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "www.youtube-nocookie.com",
        )
        ntv = host in ("tv.naver.com", "tvcast.naver.com")
        if el.name == "a" and not (
            path.lower().endswith(MEDIA)
            or yt
            and (
                host == "youtu.be"
                or path.startswith(("/watch", "/shorts/", "/embed/", "/live/"))
            )
            or ntv
            and path.startswith("/v/")
            or host in ("vimeo.com", "player.vimeo.com")
            and re.search(r"/\d+", path)
        ):
            continue
        if el.name == "iframe" and not (
            yt or ntv or "video" in u or "player" in u or "vimeo.com" in host
        ):
            continue
        seen.add(u)
        li = el.find_parent("li")
        key = u
        if (
            urlsplit(base).hostname == "d2.naver.com"
            and li
            and (yt or ntv)
            and "발표 영상" in li.get_text()
            and len(li.select("a[href]")) == 2
        ):
            key = id(li)
        if ntv:
            u = u.replace("http://", "https://", 1)
        groups.setdefault(key, []).append(u)
    return [sorted(g, key=lambda x: "tv.naver.com" in x) for g in groups.values()]


def sources(s):
    if not web(s):
        p = Path(s).expanduser()
        if not p.is_file():
            raise ValueError("Expected an HTTP(S) URL or a local video file")
        return [[str(p.resolve())]]
    parts = urlsplit(s)
    if parts.path.lower().endswith(MEDIA) or parts.hostname in (
        "youtu.be",
        "www.youtube.com",
        "youtube.com",
        "m.youtube.com",
        "tv.naver.com",
        "vimeo.com",
        "player.vimeo.com",
    ):
        return [[s]]
    try:
        with urlopen(
            Request(s, headers={"User-Agent": "Mozilla/5.0"}), timeout=15
        ) as r:
            if "html" in r.headers.get_content_type():
                links = discover(r.read(4_000_000), r.geturl())
                if links:
                    return links
    except OSError:
        pass
    return [[s]]


def fetch(group, folder, probe=False):
    errors = []
    for u in group:
        if not web(u):
            return Path(u), Path(u).name, None
        try:
            opts = {
                "quiet": True,
                "noprogress": True,
                "noplaylist": True,
                "playlistend": 1,
                "socket_timeout": 20,
                "retries": 2,
                "extractor_retries": 1,
                "ffmpeg_location": shutil.which("ffmpeg"),
                "outtmpl": str(folder / "source.%(ext)s"),
                "merge_output_format": "mkv",
                "format": "bv*[height<=1080]+ba/b[height<=1080]/b/bv*+ba/bv",
                "match_filter": lambda info, *, incomplete=False: (
                    "Live streams are unsupported" if info.get("is_live") else None
                ),
            }
            with yt_dlp.YoutubeDL(opts) as y:
                info = y.extract_info(u, download=not probe)
                if not info:
                    raise ValueError("No finished recording found")
                if "entries" in info:
                    info = next((x for x in info["entries"] if x), None)
                    if not info:
                        raise ValueError("No media in playlist")
                url = info.get("webpage_url") or u
                if not web(url):
                    url = u
                url = public_url(url)
                if info.get("extractor_key") == "Youtube":
                    url = "https://www.youtube.com/watch?v=" + info["id"]
                files = [
                    p
                    for p in folder.glob("source.*")
                    if p.suffix not in (".part", ".ytdl")
                ]
                if not probe and not files:
                    raise ValueError("No video downloaded")
                return (
                    (None if probe else max(files, key=lambda f: f.stat().st_size)),
                    info.get("title") or "Video",
                    url,
                )
        except (yt_dlp.utils.DownloadError, ValueError) as e:
            errors.append(str(e))
            for p in folder.glob("source.*"):
                p.unlink()
    raise ValueError(
        "No usable recording. Try another published link or an authorized file. "
        + " ".join(errors)[-350:]
    )


def transcribe(video, model, language, folder):
    wav = folder / "audio.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-i",
            str(video),
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(wav),
        ],
        check=True,
    )
    if sys.platform == "darwin" and platform.machine() == "arm64":
        import mlx_whisper

        repo = "mlx-community/whisper-" + model + "-mlx"
        result = mlx_whisper.transcribe(
            str(wav),
            path_or_hf_repo=repo,
            language=language,
            verbose=None,
            condition_on_previous_text=False,
        )
        return result["language"], [
            {
                "start": round(s["start"], 2),
                "end": round(s["end"], 2),
                "text": s["text"].strip(),
            }
            for s in result["segments"]
            if s["text"].strip()
        ]
    from faster_whisper import WhisperModel

    engine = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = engine.transcribe(
        str(wav), language=language, condition_on_previous_text=False
    )
    return info.language, [
        {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
        for s in segments
        if s.text.strip()
    ]


def frames(video, out, step):
    assets = out / "assets"
    assets.mkdir()
    picks = []
    last = None
    target = 0
    scores = {}
    with av.open(str(video)) as container:
        if not container.streams.video:
            raise ValueError("The source has no video track")
        stream = container.streams.video[0]
        stream.thread_type = "AUTO"
        origin = (container.start_time or 0) / av.time_base
        frame_duration = 1 / float(stream.average_rate or 25)
        end = 0
        for frame in container.decode(stream):
            if frame.time is None:
                continue
            t = max(0, float(frame.time) - origin)
            end = t
            if t + 0.001 < target:
                continue
            target = t + step
            img = frame.to_image()
            small = np.asarray(img.resize((96, 54)), dtype=np.float32)
            diff = 0 if last is None else np.abs(small - last).mean()
            last = small
            if small.std() < 5:
                continue
            # Prefer a settled view after a cut, limit high-motion footage to one per bucket.
            if diff > 12 and picks and t - picks[-1]["time"] < 8:
                continue
            distance = (
                100 if not picks else float(np.abs(small - picks[-1]["thumb"]).mean())
            )
            if distance < 3:
                continue
            bucket = int(t // max(3, step * 2))
            if bucket in scores and scores[bucket] >= distance:
                continue
            if bucket in scores:
                # Preserve the first readable screen of a rapid sequence.
                if len(picks) == 1:
                    continue
                picks.pop()
            scores[bucket] = distance
            idx = len(picks) + 1
            name = f"assets/{idx:04d}.webp"
            img.thumbnail((1600, 1200))
            img.save(out / name, quality=88)
            picks.append({"id": idx, "time": round(t, 2), "file": name, "thumb": small})
    if not picks:
        raise ValueError("No readable frames found. Try a smaller --step.")
    for pick in picks:
        del pick["thumb"]
    for offset in range(0, len(picks), 12):
        batch = picks[offset : offset + 12]
        sheet = Image.new("RGB", (960, 212 * ((len(batch) + 2) // 3)), "#111827")
        draw = ImageDraw.Draw(sheet)
        for i, f in enumerate(batch):
            with Image.open(out / f["file"]) as im:
                im.thumbnail((314, 176))
                x, y = i % 3 * 320, i // 3 * 212
                sheet.paste(im, (x + 3, y))
                draw.text(
                    (x + 5, y + 180),
                    f"#{f['id']}   {stamp(f['time'])}",
                    fill="white",
                    font_size=17,
                )
        sheet.save(out / f"sheet-{offset // 12 + 1:03d}.jpg", quality=87)
    return picks, round(end + frame_duration, 2)


def cli():
    ap = argparse.ArgumentParser()
    subs = ap.add_subparsers(dest="cmd", required=True)
    for name in ("list", "probe", "prepare"):
        p = subs.add_parser(name)
        p.add_argument("source")
        if name != "list":
            p.add_argument("--item", type=int)
        if name == "prepare":
            p.add_argument("-o", "--out", required=True, type=Path)
            p.add_argument("--model", choices=["tiny", "base", "small"], default="base")
            p.add_argument(
                "--language", help="Spoken language code, e.g. ko. Default: detect"
            )
            p.add_argument("--step", type=float, default=1.0)
    r = subs.add_parser("render")
    r.add_argument("out", type=Path)
    args = ap.parse_args()
    if args.cmd == "render":
        return render(args.out)
    groups = sources(args.source)
    if args.cmd == "list":
        print(json.dumps(dict(enumerate(groups, 1)), ensure_ascii=False, indent=2))
        return
    if len(groups) > 1 and args.item is None:
        raise ValueError(f"{len(groups)} videos. Run list, then pass --item N.")
    item = args.item if args.item is not None else 1
    if not 1 <= item <= len(groups):
        raise ValueError("Invalid item number")
    group = groups[item - 1]
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        if not shutil.which("ffmpeg"):
            exe = tmp / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
            if os.name == "nt":
                shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), exe)
            else:
                exe.symlink_to(imageio_ffmpeg.get_ffmpeg_exe())
            os.environ["PATH"] = str(tmp) + os.pathsep + os.environ["PATH"]
        if args.cmd == "probe":
            print(fetch(group, tmp, True)[1:])
            return
        if not 0.2 <= args.step <= 30:
            raise ValueError("Use --step between 0.2 and 30 seconds")
        out = args.out.resolve()
        key = hashlib.sha256(
            json.dumps(
                [
                    group,
                    args.model,
                    args.language,
                    args.step,
                    None if web(group[0]) else Path(group[0]).stat().st_mtime_ns,
                ]
            ).encode()
        ).hexdigest()
        if (out / "evidence.json").exists() and load(out / "evidence.json")[
            "key"
        ] == key:
            print("Reusing existing evidence", out)
            return
        if out.exists():
            raise ValueError("Use a new output directory for new input or settings")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as stage:
            work = Path(stage) / "notes"
            work.mkdir()
            video, title, url = fetch(group, tmp)
            print("Selecting frames...", flush=True)
            picks, duration = frames(video, work, args.step)
            print("Transcribing...", flush=True)
            lang, segs = transcribe(video, args.model, args.language, tmp)
            if not segs:
                raise ValueError("No speech detected")
            save(work / "transcript.json", segs)
            save(
                work / "evidence.json",
                {
                    "key": key,
                    "title": title,
                    "source": url,
                    "duration": duration,
                    "language": lang,
                    "model": args.model,
                    "frames": picks,
                },
            )
            (work / "timeline.txt").write_text(
                "\n".join(f"{stamp(s['start'])}  {s['text']}" for s in segs),
                encoding="utf-8",
            )
            work.rename(out)
            print(out, len(picks), "frames", len(segs), "segments")


if __name__ == "__main__":
    try:
        cli()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as e:
        sys.exit(str(e))
