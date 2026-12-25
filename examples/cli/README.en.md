# Where should the most important line of CLI output go?

FOSDEM 2025 · Hartmut Obendorf · CC BY 2.0 BE After a long command finishes, the user is looking near the next prompt. That makes the last lines a good place for the outcome and next action. But when another program consumes the output, a friendly extra line can become stray data.

**Limits** If color or a disappearing progress indicator carries the only success or failure signal, someone reading the log later may miss it. The speaker also acknowledged unfinished work on announcing state changes to screen readers.

**Note author’s suggested check** Run the same command in a terminal and redirect its output to a file. Can you diagnose the failure and retry from the last few lines? Can the same parser still read the machine-oriented output?

Evidence · [00:10:17](#c6) · [00:11:25](#c7) · [00:16:45](#c11)

## [00:00:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=0) · Commands are interfaces

![A comic appears beneath a question about CLI design.](assets/0006.webp)

00:01:35 · A comic appears beneath a question about CLI design.

- The command line began as an interactive way to receive a response. A user who misreads the result may choose the wrong next command.

## [00:02:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=120) · What developers and designers each bring

![A terminal prompt uses color to separate information.](assets/0017.webp)

00:02:42 · A terminal prompt uses color to separate information.

- Developers understand implementation constraints. Designers ask what the user needs to accomplish.
- Even experts would rather not relearn an occasional command every time.

## [00:04:57](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=297) · What remains after a command finishes?

![The slide lists areas where design can help.](assets/0026.webp)

00:06:16 · The slide lists areas where design can help.

- Graphical interfaces often keep the current state visible. A CLI must communicate what changed between one command and the next.

## [00:07:20](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=440) · Map the concepts before listing commands

![The slide separates objects and actions.](assets/0027.webp)

00:07:26 · The slide separates objects and actions.

- Identify the things the tool manages and what people can do with them. Users infer the tool’s capabilities from its command structure.

## [00:08:10](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=490) · Keep the first help screen focused

![The help text groups commands by purpose.](assets/0030.webp)

00:09:26 · The help text groups commands by purpose.

- Canonical uses short verbs for core tasks and groups more advanced commands.
- A new user should be able to infer the tool’s purpose from just a few commands.

<a id="c6"></a>

## [00:10:17](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=617) · Why the last line gets more attention

![The slide covers layout and feedback.](assets/0031.webp)

00:10:17 · The slide covers layout and feedback.

- Long output pushes the first line off screen. What stays just above the prompt matters.
- A table for human readers and one passed to another program have different requirements.

<a id="c7"></a>

## [00:11:25](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=685) · Quiet and verbose modes

- Every verbosity level needs its own decisions about what information survives. Routine use and troubleshooting call for different details.

> **Note author’s interpretation**
>
> Trigger the same error in normal and verbose modes. The normal output should still tell the user what to try next.

## [00:12:14](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=734) · Compressing progress across several tasks

![The slide shows multiple progress indicators.](assets/0033.webp)

00:12:15 · The slide shows multiple progress indicators.

- When several tasks run together, distinguish the progress of each task from the progress of the entire operation.

## [00:12:48](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=768) · Turn an input error into a next step

![Ubuntu suggests ways to install a missing command.](assets/0037.webp)

00:14:25 · Ubuntu suggests ways to install a missing command.

- A tool can suggest a similar command when it does not recognize a word. In the example Ubuntu cannot find docker, so it offers package names and installation commands.

## [00:14:43](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=883) · When developers don’t see the problem

![The slide compares levels of detail.](assets/0039.webp)

00:14:43 · The slide compares levels of detail.

- In the Q&amp;A, Obendorf suggests bringing developers together with users to watch how they work. He cautions that this approach may not always help.

<a id="c11"></a>

## [00:16:45](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=1005) · Don’t depend on color or transient output

- Redrawing the screen or adding color can help readers scan progress. The meaning must survive when those cues are unavailable.
- Announcing changes to screen readers still needs further work.

## [00:19:10](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=1150) · Would removing short flags make commands easier to share?

- An attendee argues that long names communicate intent. Obendorf also wants to preserve convenience for frequent manual use.
- The compromise is to give every short flag a long form and reserve abbreviations for common options.

## [00:21:30](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=1290) · The cost of putting verbs first

- Canonical emphasizes the action. An attendee points out that starting with the object makes it easier to narrow down actions through completion.
- Obendorf describes suggesting suitable actions even when the user types the object first.

## [00:23:30](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4#t=1410) · Should the CLI mirror the API?

- APIs often separate domains by object. A CLI can instead start with the action the user has in mind.
- Coupling the two could force a change to one whenever the other evolves. The team chose to let them evolve independently.

> **Note author’s interpretation**
>
> If an internal API splits in two while the user’s task stays the same, ask whether the user should have to run two commands.

[Video frames · FOSDEM 2025](https://video.fosdem.org/2025/k3201/fosdem-2025-4832-cli-design-for-designers-and-developers.mp4) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/)
