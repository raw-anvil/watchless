# Watchless reference

[English](../README.md) · [한국어](../README.ko.md)

The first run downloads Python dependencies and the selected Whisper model. Apple Silicon uses MLX Whisper. Other platforms use faster-whisper on CPU. System FFmpeg is preferred, with imageio-ffmpeg as a fallback. Install full FFmpeg with ffprobe for formats that require it.

## First-run check and sharing

Run from the repository root or installed skill directory with uv on PATH.

```sh
uv run --python 3.11 scripts/watchless.py doctor
uv run --python 3.11 scripts/watchless.py render NOTES --share
```

The first command checks imports and generates a short silent audio sample through FFmpeg. It does not fetch model weights or test remote access. The second requires authored notes. It writes only share.html, leaving existing exports alone. Send only that file after reviewing visible content. It still includes images and the author's text. No files are published automatically.

## What runs where

1. The helper finds public embeds and direct links, or passes the URL to yt-dlp. It asks for one recording at a time.
2. PyAV decodes the video. The sampler compares small RGB frames, skips near-duplicates and waits for large transitions to settle. It builds timestamped contact sheets and full-size WebP candidates up to 1600 × 1200.
3. Whisper transcribes locally. Your agent views the sheets and selected frames, reads the timed text, and writes the chapter summaries. **The command line alone does not generate semantic summaries.** No separate speech API key is needed. Your agent’s usual usage fees and data handling still apply.
4. The renderer checks chapter order and frame timing. It writes a self-contained `index.html` with inline WebP images, chapter navigation and expandable transcripts. Use `render --bundle` to additionally export Markdown and ZIP. The working directory also contains the transcript, evidence, candidate images and agent-authored chapters.

Use only recordings you have permission to process. Source links and transcripts can contain sensitive information. Review the output before sharing. This local tool is for trusted inputs, not a public URL-fetching service. Temporary downloads are discarded after processing. Reusing the same output directory with matching input and settings reuses evidence. Choose a fresh directory for updated content.

## Long recordings and capture modes

Use `prepare --mode slides` for smaller slide differences, `--mode code` for local edits or `--mode demo` for fast UI transitions. Mixed content defaults to `auto`. Code and demo default to 0.5-second sampling. More sensitive settings can capture extra cursor motion.

Audio is processed in 300-second chunks by default. Adjust with `--chunk-seconds` (30–1800). A hard cut may split speech, so review boundary phrases. Retrying the same prepare command downloads remote media again, verifies the file fingerprint, then reuses finished frame selection and completed transcript chunks. An interrupted frame pass starts over. The hidden sibling directory `.<output>.watchless-*` contains private intermediate files until success. Remove it if abandoning a run. Use a separate output per concurrent job.

## Chapter depth

The agent chooses boundaries from changes in subject, evidence and demonstration state. A short code walkthrough can warrant separate chapters for the implementation and its output. Repeated slides can share one chapter. Use a brief overview for a quick read and keep the full outline underneath.

During rendering, the CLI flags sections with substantial speech and several visual changes, or a large amount of speech alone. Review the flagged sections for missing topics. These are heuristics, not a requirement to split on a timer. The public demos omit private working evidence, so review the original preparation directory before publishing.

### A brief that stands alone

For technical talks, pair the top-level summary with an optional `takeaway` object in chapters.json. For example, if chapters start at 0 and 125 seconds, add this field alongside `chapters`.

```json
{ "takeaway": {
  "limit": "The migration was still in progress at the time of the talk.",
  "check": "Verify that a fresh administrator session can connect after restart.",
  "starts": [0, 125]
} }
```

Use the actual start seconds in the notes, before any source offset. HTML and Markdown link to the corresponding chapters. The renderer checks references and required fields. The agent must check the claims against the talk. See [the complete talks review](evaluation.md).

## Source coverage

| Input | Scope |
| --- | --- |
| YouTube | Public videos through yt-dlp. Chapter links seek to the start time. |
| Article, conference or course pages | Resolve video/source tags, iframes, Open Graph, Twitter player cards, JSON-LD VideoObject, lazy players and linked recordings. Use `--item` for multiple talks. |
| NAVER TV, Vimeo, conference sites | Best effort via supported extractors or embedded players. Some older NAVER TV URLs redirect and fail. |
| MP4, WebM, MOV, HLS, DASH and local files | Use a readable recording with both speech and video. Seek links depend on player support. |
| JavaScript-only pages | Retry with `--browser` using installed Chrome or Playwright Chromium. A temporary profile inspects rendered frames and public media requests. No user cookies or login automation. |

Live streams and DRM-protected recordings are unsupported. Hosts may block requests or change players. Fast edits or small on-screen changes can be missed. Transcripts can contain mistakes. Long videos need disk space, decoding time and agent context.

## Finding a player on a web page

Direct sources go to yt-dlp. Unknown sites are scanned for media hints, then the generic extractor can try the page itself. A discovered URL is a candidate, not a playback guarantee. For a JavaScript app, set `PAGE` to the public page URL and add `--browser` to each command. Check the list before choosing an item.

```sh
PAGE='https://d2.naver.com/news/9972986'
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

For a local recording, replace the URL with a path and omit `--item`. Use `--model tiny` for a smoke test, `base` by default, or `small` for a larger model. For rapid slides, try `--step 0.5` in a new directory. The sampler normally waits for two sample intervals between picks and skips large transitions until they settle. Shorter intervals can generate more images. Only supply `--language` for a known spoken language.

## Refresh the examples

The [main demo](https://raw-anvil.github.io/watchless/) uses [NAVER D2’s first talk](https://d2.naver.com/news/9972986), [Go를 프로젝트에 적용한다는 것은](https://www.youtube.com/watch?v=B5WKKyPkJxc), presented by 도경태 and 김기훈 in May 2017. The full recording was processed locally with Whisper base in Korean. The public example contains reviewed, timestamped notes and selected frames for each topic, including audience questions. The raw transcript and video are omitted. Playback uses YouTube.

The [short demo](https://raw-anvil.github.io/watchless/queue.html) uses a bundled eight-second test recording and includes the machine transcript. Both demos share their evidence between languages.

Edit `chapters.json` (Korean) or `chapters.en.json` (English) in the relevant example directory (including `examples/mysql`, `examples/gcc` and `examples/cli`), then run from the repository root.

```sh
python3 scripts/refresh_examples.py
python3 scripts/refresh_examples.py --check
```

The first command rebuilds both README tables, HTML notes and Markdown examples. The second compares them with the committed files. The live demo reads the same chapter JSON. To preview it, run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root and open the local server in a browser.

## Tests

```sh
uv run --python 3.11 --with av,beautifulsoup4,imageio-ffmpeg,numpy,pillow,yt-dlp python -m unittest discover -s tests -v
```

The tests generate a small video locally and cover source discovery, frame timing, deduplication, safe rendering, invalid chapter selection, README links and chapter anchors. They do not need model weights or live video services.

For a local frame selection benchmark run `uv run --with av,numpy,pillow python tests/benchmark.py clip.mp4`. It measures three passes with one-second sampling, reports the median and prints selected times. Peak RSS is for the whole process. This excludes fetching, speech recognition and agent review.

## Reading and evaluation

Open the saved HTML offline. Use the topic links or press / to search titles, bullets, captions and included speech. Enter opens the first match. J and K step through matches, Esc clears the filter or closes a zoomed image. The chapter time goes to the explanation, and the caption time goes to the captured frame where seeking is supported.

Run `python3 tests/quality.py` for a regression check against 15 hand-selected D2 reference moments. A distinctive phrase must occur within 90 seconds of the reference to count as covered. The report counts chapter starts within 15 seconds, mean absolute start error for covered moments, and the proportion of normalized identical chapter texts beyond the first occurrence. These checks cannot grade factual accuracy, paraphrased repetition or unseen videos. Review decisions, trade-offs and figures against the recording.

## Short comparison examples

The [gallery](https://raw-anvil.github.io/watchless/#compare) pairs three original, scripted videos with synchronized notes. The coding, interview and walking examples use eSpeak NG synthetic narration, author-supplied English captions and local Whisper base transcripts. The interview and itinerary are fictional. The code example illustrates a filter with a prepared dataset. Machine transcripts retain recognition errors so readers can compare them with the reviewed notes. Use the same refresh command for all three directories.
