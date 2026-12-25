# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "yt-dlp[default]>=2025.6.30", "imageio-ffmpeg>=0.6", "pillow>=11",
#   "playwright>=1.45", "beautifulsoup4>=4.12", "av>=14", "numpy>=1.26",
#   "mlx-whisper>=0.4.2; sys_platform == 'darwin' and platform_machine == 'arm64'",
#   "faster-whisper>=1.1; sys_platform != 'darwin' or platform_machine != 'arm64'",
# ]
# ///
"""Local video evidence pipeline. The invoking agent authors the summaries."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from report import render, stamp


def save(p, data):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    tmp.replace(p)


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def arguments():
    ap = argparse.ArgumentParser()
    subs = ap.add_subparsers(dest="cmd", required=True)
    for name in ("list", "probe", "prepare"):
        p = subs.add_parser(name)
        p.add_argument("source")
        p.add_argument(
            "--browser",
            action="store_true",
            help="Inspect a JavaScript-rendered public page in an isolated browser",
        )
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
    r.add_argument(
        "--bundle", action="store_true", help="Also write Markdown and portable zip"
    )
    return ap.parse_args()


def ensure_ffmpeg(tmp):
    if not shutil.which("ffmpeg"):
        import imageio_ffmpeg

        exe = tmp / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if os.name == "nt":
            shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), exe)
        else:
            exe.symlink_to(imageio_ffmpeg.get_ffmpeg_exe())
        os.environ["PATH"] = str(tmp) + os.pathsep + os.environ["PATH"]


def reusable(out, key):
    from visuals import sheet_batches

    manifest = out / "evidence.json"
    if not manifest.is_file():
        return False
    try:
        meta = load(manifest)
        if not isinstance(meta, dict) or meta.get("key") != key:
            return False
        frames = meta["frames"]
        segments = load(out / "transcript.json")
        if not frames or not isinstance(segments, list) or not segments:
            raise ValueError("Empty evidence")
        files = [out / "timeline.txt", *(out / f["file"] for f in frames)]
        files.extend(path for path, _ in sheet_batches(out, frames))
        for path in files:
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(f"Missing or empty {path.name}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise ValueError(
            f"Incomplete evidence: {exc}. Retry in a new output directory."
        ) from exc
    return True


def prepare(args, group, tmp):
    from acquire import fetch
    from discovery import web
    from speech import transcribe
    from visuals import frames

    if not 0.2 <= args.step <= 30:
        raise ValueError("Use --step between 0.2 and 30 seconds")
    out = args.out.resolve()
    key = hashlib.sha256(
        json.dumps(
            [
                "preview-v3",
                group,
                args.model,
                args.language,
                args.step,
                None if web(group[0]) else Path(group[0]).stat().st_mtime_ns,
            ]
        ).encode()
    ).hexdigest()
    if reusable(out, key):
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


def cli():
    args = arguments()
    if args.cmd == "render":
        return render(args.out, bundle=args.bundle)
    from discovery import sources

    groups = sources(args.source, args.browser)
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
        ensure_ffmpeg(tmp)
        if args.cmd == "probe":
            from acquire import fetch

            print(fetch(group, tmp, True)[1:])
            return
        prepare(args, group, tmp)


if __name__ == "__main__":
    try:
        cli()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as e:
        sys.exit(str(e))
