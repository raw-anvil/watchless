# Watchless

**Turn a video into notes you can skim.** Watchless pairs real frames with what the speaker said at that moment. Your agent delivers one HTML file you can read offline.

**[▶ Explore the NAVER D2 talk](https://raw-anvil.github.io/watchless/)** · [Open the HTML notes](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html) · [Install](#install) · [한국어](README.ko.md)

[Compare video and notes for a coding example, mock interview and walking guide](https://raw-anvil.github.io/watchless/#compare)

### A 57-minute engineering talk, topic by topic

[NAVER D2](https://d2.naver.com/news/9972986) · [Adopting Go on a live project](https://www.youtube.com/watch?v=B5WKKyPkJxc) · 도경태 and 김기훈 (Samsung SDS) · May 2017

How did a Java team learn Go while shipping on a deadline? Click either frame to open the corresponding notes.

<!-- demo:start -->
| 25:50 · From commit to AWS | 49:08 · Why the slide says two days and the speaker says three |
| --- | --- |
| [![The diagram connects Git and Jenkins to the test, build and deployment steps on AWS.](examples/d2-go/assets/0111.webp)](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html#c16) | [![The chart title gives the ACT average as two days.](examples/d2-go/assets/0185.webp)](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html#c31) |
| Follow a commit through Jenkins tests and a binary swap on AWS. | Two days was the ACT average. This project took about three days per story. |
<!-- demo:end -->

### FOSDEM 2025 · Illustrated HTML notes

| [MySQL 8.4 at Booking.com](https://raw-anvil.github.io/watchless/examples/mysql/index.en.html) | [GCC and switch statements](https://raw-anvil.github.io/watchless/examples/gcc/index.en.html) | [Designing a CLI](https://raw-anvil.github.io/watchless/examples/cli/index.en.html) |
| --- | --- | --- |
| [![MySQL 8.4 at Booking.com](examples/mysql/assets/0030.webp)](https://raw-anvil.github.io/watchless/examples/mysql/index.en.html) | [![GCC and switch statements](examples/gcc/assets/0021.webp)](https://raw-anvil.github.io/watchless/examples/gcc/index.en.html) | [![Designing a CLI](examples/cli/assets/0037.webp)](https://raw-anvil.github.io/watchless/examples/cli/index.en.html) |
| 32:23 · [English](https://raw-anvil.github.io/watchless/examples/mysql/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/mysql/index.html) | 18:04 · [English](https://raw-anvil.github.io/watchless/examples/gcc/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/gcc/index.html) | 24:54 · [English](https://raw-anvil.github.io/watchless/examples/cli/index.en.html) · [한국어](https://raw-anvil.github.io/watchless/examples/cli/index.html) |

Simon Mudd · Filip Kastl · Hartmut Obendorf · [FOSDEM 2025](https://video.fosdem.org/2025/) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/) · [Review method](docs/evaluation.md)

[Markdown](examples/d2-go/README.en.md) · [8-second sample](https://raw-anvil.github.io/watchless/queue.html) · [CLI reference](docs/usage.md)

## Install

You’ll need [Node.js](https://nodejs.org/), [uv](https://docs.astral.sh/uv/) and an agent that can inspect images. For YouTube, add [Deno](https://deno.com/) to your path.

Run the install command for your agent, then try the prompt in a new session.

### Codex

```sh
npx skills add raw-anvil/watchless --skill watchless -a codex
```

```text
$watchless https://www.youtube.com/watch?v=B5WKKyPkJxc Make illustrated English HTML notes covering each topic, code example, test result and Q&A.
```

### Claude Code

```sh
npx skills add raw-anvil/watchless --skill watchless -a claude-code
```

```text
/watchless https://www.youtube.com/watch?v=B5WKKyPkJxc Make illustrated English HTML notes covering each topic, code example, test result and Q&A.
```

Use `-a codex claude-code` for both agents. Add `-g` for a global install. You can also supply a local recording path.

## Reading the notes

### What would you measure before switching languages?

[Two days vs. three](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html#c31) looks like a slowdown. But the two-day figure belongs to a different group. Seven chapters separate the note author’s interpretation from the talk so you can check the reasoning against the slide and timestamp.

Ask for **a shareable HTML file** to omit source links and transcript blocks. Check the screenshots and written notes before sending it. [First-run checks](docs/usage.md) · [Evaluation and limitations](docs/evaluation.md)

- **Skim** the takeaways and jump to the chapter behind each one.
- **Inspect** the original frame at full size and expand the transcript when included. The D2 demo includes summaries and separate interpretations, with no raw transcript.
- **Replay** a moment using its timestamp when the source player supports seeking.

## Sources and privacy

Watchless accepts public video links, embedded talks, direct media URLs and local recordings. Support varies by player. Live streams and DRM-protected recordings are unsupported. See [source coverage](docs/usage.md#source-coverage) for browser discovery and limitations.

Whisper runs locally and downloads its model on first use. Your [agent](SKILL.md) reviews selected frames and transcript text to write the notes. Its usual data policies and usage fees apply. Only process recordings you have permission to use, and review the output before sharing.
