# Watchless

**Turn a video into notes you can skim.** Watchless pairs real frames with what the speaker said at that moment. Your agent delivers one HTML file you can read offline.

[한국어](README.ko.md) · [Read the sample](examples/queue/README.en.md) · [Install](#install) · [CLI reference](docs/usage.md)

[![Watchless notes showing a queue diagram, a linked takeaway and two points from the narration](examples/preview.en.png)](examples/queue/README.en.md)

In this eight-second demo, Whisper heard “Q”. The slide says “Queue”. The agent can check both before writing the notes. Expand **Transcript** to see the original transcription.

## Install

You’ll need [Node.js](https://nodejs.org/), [uv](https://docs.astral.sh/uv/) and an agent that can inspect images. For YouTube, add [Deno](https://deno.com/) to your path.

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex claude-code
```

Keep just the agent you use. Add `-g` to install across projects. Start a new session and try one of these prompts.

**Conference talk**

> Use watchless on the first talk at https://d2.naver.com/news/9972986. Summarize it in English. Pair each design decision with the slide that explains it.

**Local demo**

> Use watchless on ./demo.mp4. Show the finished code and the test run as separate chapters. Include the HTML and a Markdown bundle.

## Reading the notes

- **Skim** the takeaways and jump to the chapter behind each one.
- **Inspect** the original frame at full size and expand the timestamped transcript.
- **Replay** a moment using its timestamp when the source player supports seeking.

## Sources and privacy

Watchless accepts public video links, embedded talks, direct media URLs and local recordings. Support varies by player. Live streams and DRM-protected recordings are unsupported. See [source coverage](docs/usage.md#source-coverage) for browser discovery and limitations.

Whisper runs locally and downloads its model on first use. Your [agent](SKILL.md) reviews selected frames and transcript text to write the notes. Its usual data policies and usage fees apply. Only process recordings you have permission to use, and review the output before sharing.
