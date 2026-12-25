# Watchless

**Turn a video into notes you can skim.** Watchless pairs real frames with what the speaker said at that moment. Your agent delivers one HTML file you can read offline.

[한국어](README.ko.md) · [Read the sample](examples/queue/README.en.md) · [Install](#install) · [CLI reference](docs/usage.md)

### From video to notes in two scenes

[Download the 8-second MP4](examples/queue/talk.mp4?raw=true) · [Read the notes](examples/queue/README.en.md) · [Download the HTML](examples/queue/index.en.html?raw=true)

| 00:00 · Waiting for orders | 00:05 · Full queue |
| --- | --- |
| ![Empty queue](examples/queue/assets/0001.webp) | ![Full queue](examples/queue/assets/0002.webp) |
| Three workers are waiting for orders. | The speaker recommends slowing incoming requests to prevent delays. |

Whisper heard “Q”. The slide says “Queue”. The notes use the visual clue and keep the original transcript available in the HTML.

<details>
<summary>Preview the offline HTML</summary>

[![Watchless notes showing a queue diagram, a linked takeaway and two points from the narration](examples/preview.en.png)](examples/queue/README.en.md)

</details>

## Install

You’ll need [Node.js](https://nodejs.org/), [uv](https://docs.astral.sh/uv/) and an agent that can inspect images. For YouTube, add [Deno](https://deno.com/) to your path.

Run the install command for your agent in your project. Download the MP4 above as `talk.mp4` into that project and start a new session.

### Codex

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex
```

```text
$watchless Summarize talk.mp4 in English. Show the queue before and after it fills up.
```

### Claude Code

```sh
npx skills add raw-anvil/watchless --skill watchless -a claude-code
```

```text
/watchless Summarize talk.mp4 in English. Show the queue before and after it fills up.
```

Use `-a codex claude-code` for both agents. Add `-g` for a global install. You can replace `talk.mp4` with a public video URL.

## Reading the notes

- **Skim** the takeaways and jump to the chapter behind each one.
- **Inspect** the original frame at full size and expand the timestamped transcript.
- **Replay** a moment using its timestamp when the source player supports seeking.

## Sources and privacy

Watchless accepts public video links, embedded talks, direct media URLs and local recordings. Support varies by player. Live streams and DRM-protected recordings are unsupported. See [source coverage](docs/usage.md#source-coverage) for browser discovery and limitations.

Whisper runs locally and downloads its model on first use. Your [agent](SKILL.md) reviews selected frames and transcript text to write the notes. Its usual data policies and usage fees apply. Only process recordings you have permission to use, and review the output before sharing.
