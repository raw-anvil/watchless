# Watchless

Turn a video link into illustrated notes. Each chapter pairs a **frame decoded from the recording** with a summary of what the speaker said at that point. Open a single offline HTML file. Click a frame to enlarge it. No asset folder or server required.

Key takeaways link to the relevant scenes. Each scene pairs a frame with concise bullet points in both HTML and Markdown.

[Read the example](examples/queue/README.md) · [How the skill works](SKILL.md) · [한국어](README.ko.md)

![Two chapters from a short synthetic queue demonstration, summarized in Korean](examples/preview.png)

The preview uses an original eight-second test recording with two slides and English narration. The two stills are real frames from that fixture. The screenshots helped disambiguate Whisper’s “Q” as “queue”.

## Install

Have [uv](https://docs.astral.sh/uv/) and Node.js available. For YouTube, install [Deno](https://deno.com/) on PATH for yt-dlp’s JavaScript support.

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex claude-code
```

Use one agent name if preferred. Add `-g` for a personal install. Open a fresh session with a vision-capable agent and ask:

> Use watchless on this video link. Pick the slide that best explains each topic and summarize the accompanying speech in Korean. Include links back to the recording.

> 이 발표를 watchless로 정리해 줘. 코드가 완성된 장면과 실행 결과를 따로 보여 주고 발표자가 설명한 이유를 같이 적어 줘.

The first run downloads Python dependencies and the selected Whisper model. Apple Silicon uses MLX Whisper. Other platforms use faster-whisper on CPU. System FFmpeg is preferred, with imageio-ffmpeg as a fallback. Install full FFmpeg with ffprobe for formats that require it.

## What runs where

1. The helper finds public embeds and direct links, or passes the URL to yt-dlp. It asks for one recording at a time.
2. PyAV decodes the video. The sampler compares small RGB frames, skips near-duplicates and waits for large transitions to settle. It builds timestamped contact sheets and full-size WebP candidates up to 1600 × 1200.
3. Whisper transcribes locally. Your agent views the sheets and selected frames, reads the timed text, and writes the chapter summaries. **The command line alone does not generate semantic summaries.** No separate speech API key is needed. Your agent’s usual usage fees and data handling still apply.
4. The renderer checks chapter order and frame timing. It writes a self-contained `index.html` with inline WebP images, chapter navigation and expandable transcripts. Use `render --bundle` to additionally export Markdown and ZIP. The working directory also contains the transcript, evidence, candidate images and agent-authored chapters.

Use only recordings you have permission to process. Source links and transcripts can contain sensitive information. Review the output before sharing. This local tool is for trusted inputs, not a public URL-fetching service. Temporary downloads are discarded after processing. Reusing the same output directory with matching input and settings reuses evidence. Choose a fresh directory for updated content.

## Source coverage

| Input | Scope |
| --- | --- |
| YouTube | Public videos through yt-dlp. Chapter links seek to the start time. |
| Article, conference or course pages | Resolve video/source tags, iframes, Open Graph, Twitter player cards, JSON-LD VideoObject, lazy players and linked recordings. Use `--item` for multiple talks. |
| NAVER TV, Vimeo, conference sites | Best effort via supported extractors or embedded players. Some older NAVER TV URLs redirect and fail. |
| MP4, WebM, MOV, HLS, DASH and local files | Use a readable recording with both speech and video. Seek links depend on player support. |
| JavaScript-only pages | Retry with `--browser` using installed Chrome or Playwright Chromium. A temporary profile inspects rendered frames and public media requests. No user cookies or login automation. |

Live streams and DRM-protected recordings are unsupported. Hosts may block requests or change players. Fast edits or small on-screen changes can be missed. Transcripts can contain mistakes. Long videos need disk space, decoding time and agent context.

## Any public recording, not just a particular site

Direct sources go to yt-dlp. Unknown sites are scanned for media hints, then the generic extractor can try the page itself. A discovered URL is a candidate, not a playback guarantee. For a JavaScript app, add `--browser` to each command:

```sh
uv run --python 3.11 scripts/watchless.py list "$PAGE" --browser
uv run --python 3.11 scripts/watchless.py probe "$PAGE" --browser --item 1
uv run --python 3.11 scripts/watchless.py prepare "$PAGE" --browser --item 1 -o watchless-notes
```

Check the title before choosing an item. Ads, multi-player pages, or a required click can confuse discovery. Browser mode does not click, sign in or defeat DRM. URL lists may contain transient query strings. Keep them private.

## Reproduce from a checkout

```sh
VIDEO='https://d2.naver.com/news/9972986'
uv run --python 3.11 scripts/watchless.py list "$VIDEO"
uv run --python 3.11 scripts/watchless.py probe "$VIDEO" --item 1
uv run --python 3.11 scripts/watchless.py prepare "$VIDEO" --item 1 --language ko -o watchless-notes
# Have your agent inspect the sheets and transcript and write chapters.json as in SKILL.md.
uv run --python 3.11 scripts/watchless.py render watchless-notes
```

For a local recording, replace the URL with a path and omit `--item`. Use `--model tiny` for a smoke test, `base` by default, or `small` for a larger model. Set `--step` in seconds to adjust sampling. Only supply `--language` for a known spoken language.

## Tests

```sh
uv run --python 3.11 --with av,beautifulsoup4,imageio-ffmpeg,numpy,pillow,yt-dlp python -m unittest discover -s tests -v
```

The tests generate a small video locally and cover source discovery, frame timing, deduplication, safe rendering and invalid chapter selection. They do not need model weights or live video services.

For a local frame selection benchmark run `uv run --with av,numpy,pillow python tests/benchmark.py clip.mp4`. It measures three passes with one-second sampling, reports the median and prints selected times. Peak RSS is for the whole process. This excludes fetching, speech recognition and agent review.
