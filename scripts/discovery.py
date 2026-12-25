"""Discover public recordings without a site allowlist."""

import json
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from yt_dlp.extractor import gen_extractor_classes

MEDIA = (
    ".mp4",
    ".mov",
    ".webm",
    ".mkv",
    ".m4v",
    ".m3u8",
    ".mpd",
    ".ogv",
    ".avi",
    ".flv",
    ".mpg",
    ".mpeg",
    ".ts",
    ".m2ts",
    ".wmv",
    ".mxf",
    ".3gp",
)
MAX_HTML = 4_000_000
VIDEO_LABEL = re.compile(
    r"\b(video|watch|recording|webinar|replay|talk|lecture)\b|영상|동영상|다시보기|動画|視聴",
    re.IGNORECASE,
)


def web(url):
    try:
        p = urlsplit(url)
        return p.scheme in ("http", "https") and bool(p.hostname) and p.username is None
    except ValueError:
        return False


def public_url(url):
    parsed = urlsplit(url)
    if not web(url) or (parsed.query and parsed.path.lower().endswith(MEDIA)):
        return None
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))


@lru_cache(maxsize=1)
def extractors():
    return tuple(
        c for c in gen_extractor_classes() if c.ie_key() != "Generic" and c.working()
    )


@lru_cache(maxsize=1024)
def provider(url):
    return next((c.ie_key() for c in extractors() if c.suitable(url)), None)


def structured_videos(data):
    if isinstance(data, list):
        for obj in data:
            yield from structured_videos(obj)
    if not isinstance(data, dict):
        return
    if "VideoObject" in str(data.get("@type", "")):
        yield [data.get(k) for k in ("contentUrl", "embedUrl", "url")]
    for obj in data.values():
        yield from structured_videos(obj)


def discover(html, base):
    soup = BeautifulSoup(html, "html.parser")
    root = soup.select_one("base[href]")
    if root:
        base = urljoin(base, root["href"])
    seen = set()
    groups = []

    def add(*values):
        group = []
        for value in values:
            if not isinstance(value, str) or not value.strip() or value.startswith("#"):
                continue
            try:
                u = urljoin(base, value.strip())
            except ValueError:
                continue
            if web(u) and u not in seen:
                seen.add(u)
                group.append(u)
        if group:
            groups.append(group)

    # Group only explicit D2 mirror pairs, never unrelated adjacent talks.
    if urlsplit(base).hostname == "d2.naver.com":
        for li in soup.select("li"):
            urls = [urljoin(base, a["href"]) for a in li.select("a[href]")]
            if (
                len(urls) == 2
                and "발표 영상" in li.get_text()
                and {urlsplit(u).hostname for u in urls} == {"tv.naver.com", "youtu.be"}
            ):
                add(
                    *(
                        u.replace("http://tv.naver.com", "https://tv.naver.com")
                        for u in sorted(urls, key=lambda u: "tv.naver.com" in u)
                    )
                )
                seen.update(urls)
    for tag in soup.select("video,iframe,embed,object,video-js"):
        urls = [tag.get(k) for k in ("data-src", "data-lazy-src", "src", "data")]
        urls.extend(
            source.get("src") or source.get("data-src")
            for source in tag.select("source")
        )
        if tag.name == "iframe" and any(
            str(tag.get(k)) in ("0", "1") for k in ("width", "height")
        ):
            continue
        add(*urls)
    for tag in soup.select('script[type="application/ld+json"]'):
        try:
            for candidates in structured_videos(json.loads(tag.get_text())):
                add(*candidates)
        except (ValueError, RecursionError):
            continue
    for tag in soup.select("meta[content],link[href]"):
        field = tag.get("property") or tag.get("name") or tag.get("itemprop")
        if (
            field
            in (
                "og:video",
                "og:video:url",
                "og:video:secure_url",
                "twitter:player",
                "twitter:player:stream",
                "contentUrl",
                "embedUrl",
            )
            or tag.get("as") == "video"
        ):
            add(tag.get("content") or tag.get("href"))
    for tag in soup.select("[data-video-url],[data-video-src],[data-hls],[data-mpd]"):
        add(
            *(
                tag.get(k)
                for k in ("data-video-url", "data-video-src", "data-hls", "data-mpd")
            )
        )
    for a in soup.select("a[href]"):
        href = a["href"].strip()
        if not href or href.startswith(("#", "javascript:", "mailto:")):
            continue
        try:
            u = urljoin(base, href)
        except ValueError:
            continue
        if not web(u) or u == base or u in seen:
            continue
        path = urlsplit(u).path.lower()
        if path.endswith(MEDIA) or a.get("type", "").startswith("video/"):
            add(u)
        elif path not in ("", "/") and not path.endswith(
            (".pdf", ".png", ".svg", ".jpg", ".zip")
        ):
            ie = provider(u)
            is_recording = ie and not re.search(
                "Tab|Channel|Playlist|Profile|User|Search", ie
            )
            if is_recording or VIDEO_LABEL.search(a.get_text(" ", strip=True)):
                add(u)
    return groups


def rendered_sources(url):
    """Read public DOM and media metadata in an ephemeral, signed-out browser."""
    from playwright.sync_api import Error, sync_playwright

    network = {}

    def observe(response):
        if response.status not in (200, 206):
            return
        mime = response.headers.get("content-type", "").lower().partition(";")[0]
        path = urlsplit(response.url).path.lower()
        if path.endswith((".m3u8", ".mpd")) or mime in (
            "application/vnd.apple.mpegurl",
            "application/x-mpegurl",
            "application/dash+xml",
        ):
            network[response.url] = "manifest"
        elif (
            mime.startswith("video/")
            and not path.endswith((".ts", ".m4s"))
            and response.request.resource_type == "media"
        ):
            network[response.url] = "media"

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chrome")
        except Error:
            try:
                browser = pw.chromium.launch()
            except Error as e:
                raise ValueError(
                    "Install Chrome or Playwright Chromium for --browser"
                ) from e
        try:
            page = browser.new_page(accept_downloads=False)
            page.on("response", observe)
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            try:
                page.wait_for_load_state("networkidle", timeout=5000)
            except Error:
                pass
            candidates = []
            for frame in page.frames:
                if not web(frame.url):
                    continue
                try:
                    candidates.extend(discover(frame.content(), frame.url))
                except Error:
                    continue
        except Error as e:
            raise ValueError("Browser could not load the public page") from e
        finally:
            browser.close()
    return browser_candidates(candidates, network)


def browser_candidates(candidates, network):
    """Prioritize playable files without hiding other talks on the page."""
    direct, players = [], []
    seen = set()
    for group in candidates:
        urls = [url for url in group if url not in seen]
        if not urls:
            continue
        seen.update(urls)
        if any(urlsplit(url).path.lower().endswith(MEDIA) for url in urls):
            direct.append(urls)
        else:
            players.append(urls)

    # Prefer playlists over their individual network chunks.
    manifests = [url for url, kind in network.items() if kind == "manifest"]
    streams = [[url] for url in manifests or network if url not in seen and web(url)]
    return direct + streams + players


def sources(s, browser=False):
    if not web(s):
        p = Path(s).expanduser()
        if not p.is_file():
            raise ValueError("Expected an HTTP(S) URL or a local video file")
        return [[str(p.resolve())]]
    if urlsplit(s).path.lower().endswith(MEDIA):
        return [[s]]
    if browser:
        return rendered_sources(s) or [[s]]
    if provider(s):
        return [[s]]
    try:
        with urlopen(
            Request(s, headers={"User-Agent": "Mozilla/5.0"}), timeout=15
        ) as r:
            if "html" in r.headers.get_content_type():
                return discover(r.read(MAX_HTML), r.geturl()) or [[s]]
    except OSError:
        pass
    return [[s]]
