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
import math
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
            p.add_argument(
                "--mode", choices=["auto", "slides", "code", "demo"], default="auto"
            )
            p.add_argument("--step", type=float)
            p.add_argument(
                "--chunk-seconds",
                type=int,
                default=300,
                help="Audio checkpoint interval, 30–1800 seconds",
            )
    r = subs.add_parser("render")
    r.add_argument("out", type=Path)
    subs.add_parser(
        "doctor",
        help="Check local media and speech dependencies without downloading weights",
    )
    export = r.add_mutually_exclusive_group()
    export.add_argument(
        "--share",
        action="store_true",
        help="Write only share.html without source links or transcript",
    )
    export.add_argument(
        "--bundle", action="store_true", help="Also write Markdown and portable zip"
    )
    return ap.parse_args()


def ensure_ffmpeg(tmp, env=None):
    if env is None:
        env = os.environ
    if not shutil.which("ffmpeg"):
        import imageio_ffmpeg

        exe = tmp / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if os.name == "nt":
            shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), exe)
        else:
            exe.symlink_to(imageio_ffmpeg.get_ffmpeg_exe())
        env["PATH"] = str(tmp) + os.pathsep + env["PATH"]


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


def transcribe_parts(video, args, tmp, cache, duration):
    from speech import transcribe

    language = args.language
    result = []
    for start in range(0, math.ceil(duration), args.chunk_seconds):
        part = cache / f"speech-{start}.json"
        stop = min(duration, start + args.chunk_seconds)
        if part.exists():
            print(f"Reusing speech at {stamp(start)}", flush=True)
            detected, segments = load(part)
        else:
            print(f"Transcribing {stamp(start)}–{stamp(stop)}", flush=True)
            detected, segments = transcribe(
                video, args.model, language, tmp, start, stop - start
            )
            save(part, [detected, segments])
        if segments and not language:
            language = detected
        for row in segments:
            begin = max(start, round(start + row["start"], 2))
            end = min(stop, round(start + row["end"], 2))
            if begin < end:
                result.append(dict(row, start=begin, end=end))
    return language, result


def prepare(args, group, tmp):
    from acquire import fetch
    from discovery import web
    from visuals import frames

    if args.step is None:
        args.step = 0.5 if args.mode in ("code", "demo") else 1.0
    if not 30 <= args.chunk_seconds <= 1800:
        raise ValueError("Use --chunk-seconds between 30 and 1800")
    if not 0.2 <= args.step <= 30:
        raise ValueError("Use --step between 0.2 and 30 seconds")
    out = args.out.resolve()
    key = hashlib.sha256(
        json.dumps(
            [
                "preview-v4",
                args.mode,
                args.chunk_seconds,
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
    video, title, url = fetch(group, tmp)
    with video.open("rb") as stream:
        fingerprint = hashlib.file_digest(stream, "sha256").hexdigest()
    cache = out.parent / f".{out.name}.watchless-{key[:16]}-{fingerprint[:16]}"
    cache.mkdir(mode=0o700, exist_ok=True)
    manifest = cache / "selected.json"
    work = cache / "notes"
    if manifest.is_file() and work.is_dir():
        picks, duration = load(manifest)
        print("Reusing selected frames", flush=True)
    else:
        print("Selecting frames...", flush=True)
        with tempfile.TemporaryDirectory(dir=cache) as stage:
            staging = Path(stage)
            picks, duration = frames(video, staging, args.step, args.mode)
            save(manifest, [picks, duration])
            staging.rename(work)
    lang, segs = transcribe_parts(video, args, tmp, cache, duration)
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
    for part in cache.glob("speech-*.json"):
        part.unlink()
    manifest.unlink()
    cache.rmdir()


def doctor():
    import importlib
    import platform

    backend = (
        "mlx_whisper"
        if sys.platform == "darwin" and platform.machine() == "arm64"
        else "faster_whisper"
    )
    for name in (
        "av",
        "PIL.Image",
        "numpy",
        "yt_dlp",
        "bs4",
        "playwright.sync_api",
        "imageio_ffmpeg",
        backend,
    ):
        try:
            importlib.import_module(name)
        except (ImportError, OSError) as exc:
            raise ValueError(
                f'{name} unavailable ({exc}). Retry: uv run --refresh --python 3.11 "{Path(__file__).resolve()}" doctor'
            ) from exc
    print(f"Imports OK ({backend}). Model weights and inference not tested.")
    env = os.environ.copy()

    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        bundled = not shutil.which("ffmpeg")
        ensure_ffmpeg(tmp, env)
        audio = tmp / "test.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "anullsrc",
                "-t",
                "0.25",
                "-ac",
                "1",
                "-ar",
                "16000",
                str(audio),
            ],
            env=env,
            check=True,
        )
        if audio.stat().st_size < 8000:
            raise ValueError("FFmpeg produced incomplete mono audio")
        print("FFmpeg mono audio OK", "(bundled)" if bundled else "(system)")
    if not shutil.which("deno"):
        print("Optional: install Deno for YouTube and ensure deno is on PATH.")
    print("Use probe URL to check a specific source.")


def cli():
    args = arguments()
    if args.cmd == "render":
        return render(args.out, bundle=args.bundle, share=args.share)
    if args.cmd == "doctor":
        return doctor()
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
