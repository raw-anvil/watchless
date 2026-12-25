# What we checked

## Can a reader find a specific detail?

The [D2 notes](../examples/d2-go/README.en.md) cover a 56:59 presentation. We looked for 15 manually selected terms or aliases near their reference times using [the same matcher](../tests/quality.py) on 946 raw transcript segments and on chapter text. A match uses the segment or chapter start, ignoring the author's interpretation.

| Text searched | Within 15 s | Within 90 s |
| --- | ---: | ---: |
| Raw Korean Whisper transcript | 0/15 | 5/15 |
| Korean chapters | 10/15 | 15/15 |
| English chapters | 10/15 | 15/15 |

Run `python3 tests/quality.py PATH/TO/transcript.json` with the D2 prepare output, or omit the path to check just the published notes. The transcript is not redistributed. Spelling, translation, transcription errors and chapter boundaries affect these counts. The terms were chosen with knowledge of this talk. This is a navigation regression check on one example, not a blind test of comprehension or a comparison with other products.

## Does extraction work on other recordings?

[Per-recording results](field.csv) for 36 FOSDEM 2025 talks. Each sample covers 00:10–00:30. The first 4 MiB produced two incomplete clips (13.8 s and 8.4 s). Retrying those two with 12 MiB gave 36 complete clips, 12 minutes total, 73 selected frames and 157 speech segments.

For each AV1 WebM prefix we decoded the clip at 480 pixels wide and 5 fps, H.264/AAC, sampled frames at a one-second step and ran MLX Whisper base in English. We took all overlapping cues in the corresponding .vtt file, including boundary cues. After case folding and tokenizing with Python's `\w+`, we summed the smaller count of each token in the two texts per clip. 1,477 tokens overlapped out of 1,663 Whisper tokens and 2,191 caption tokens. Captions may be automated and extend beyond the clip. Word order is ignored. This is a sanity check, not an accuracy figure.

These samples only test short opening excerpts from one conference. They do not test full-talk summaries, network discovery, later slides or speaker identification.

## Editorial review

For each interpretation check the supporting chapter, ask what alternative explanation fits the evidence, then find one decision a reader could make differently. For example, [chapter 31](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html#c31) distinguishes a group average from the team's own baseline. [Chapter 33](https://raw-anvil.github.io/watchless/examples/d2-go/index.en.html#c33) asks which work falls outside the measured interval. These are editorial checks, with no external reader study yet.
