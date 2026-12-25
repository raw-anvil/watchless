"""Resolve one recording with ordered fallback to equivalent sources."""

import shutil
from pathlib import Path

import yt_dlp
from discovery import public_url, web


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
