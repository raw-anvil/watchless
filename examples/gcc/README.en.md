# When can GCC turn a switch into arithmetic?

FOSDEM 2025 · Filip Kastl · CC BY 2.0 BE When every case assigns a constant, GCC can look up the result or compute it directly. Inputs like 1, 2, 4 and 8 become consecutive indices 0, 1, 2 and 3 when expressed as powers of two. If the result is the exponent itself, even the table can disappear.

**Limits** The example accepts only powers of two from 1 to 64. Input 8 should return 3, but input 3 must take the default branch and return −1. An integer logarithm alone loses that distinction. The audience also challenged claims about jump table speed.

**Note author’s suggested check** Before rewriting the switch, test the default cases. Compare the generated code under identical compiler flags and measure it with a realistic distribution of inputs.

Evidence · [00:02:40](#c2) · [00:12:39](#c9) · [00:15:00](#c11)

## [00:00:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=0) · Count the gaps as well as the cases

![The slide marks the input variable and gaps between the smallest and largest values.](assets/0007.webp)

00:00:41 · The slide marks the input variable and gaps between the smallest and largest values.

- The same number of cases can require a much larger table if the values are spread out.
- A sequential search does more comparisons when the match comes last or no case matches.

<a id="c2"></a>

## [00:02:40](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=160) · Look at the assignments on the right

![Two switch statements appear side by side.](assets/0009.webp)

00:02:49 · Two switch statements appear side by side.

- Both take powers of two. One returns arbitrary constants and the other returns the exponent.
- The spacing of the inputs and the pattern in the outputs explain why the optimizations differ.

## [00:03:20](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=200) · From constant assignments to a lookup

![The assignments on the left become a table and a lookup on the right.](assets/0010.webp)

00:03:23 · The assignments on the left become a table and a lookup on the right.

- When each branch assigns a constant to the same variable, the input can index a table of results.
- A few missing cases are manageable. A wide, sparse range wastes space.

## [00:04:55](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=295) · When the table follows a pattern

![The results increase by a fixed amount.](assets/0011.webp)

00:04:55 · The results increase by a fixed amount.

- Here the result is 3 × i + 5, so multiplication and addition can replace the load.
- The linear transformation described in the talk requires a range without gaps.

## [00:06:11](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=371) · Choosing between different blocks of code

![A tree branches on the result of each comparison.](assets/0015.webp)

00:06:11 · A tree branches on the result of each comparison.

- Split the candidates around a pivot and repeat on the remaining range. Each comparison can eliminate several candidates.

## [00:07:44](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=464) · What goes into a jump table?

![The code on the right contains an indirect jump.](assets/0016.webp)

00:07:48 · The code on the right contains an indirect jump.

- The earlier table stored results. A jump table stores destinations in the code.
- The input selects a destination. Large gaps can make this approach expensive too.

## [00:09:10](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=550) · When several cases do the same thing

![Several cases lead to one block, alongside a bit pattern.](assets/0017.webp)

00:09:13 · Several cases lead to one block, alongside a bit pattern.

- The question reduces to set membership. Set one bit per accepted value and test the corresponding bit.

## [00:10:26](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=626) · Turn sparse powers of two into consecutive indices

![The second switch uses exponents in place of the original powers of two.](assets/0019.webp)

00:11:30 · The second switch uses exponents in place of the original powers of two.

- The exponents form a contiguous range that can index the first example’s result table.
- Kastl explains that some checks are omitted from the slide.

> **Note author’s interpretation**
>
> Try zero, three and the next power of two beyond the accepted range. All three should still reach the original default branch.

<a id="c9"></a>

## [00:12:39](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=759) · Why the second table disappears

![The slide combines exponential and linear transformations.](assets/0021.webp)

00:12:53 · The slide combines exponential and linear transformations.

- For input 8, the first example returns 2 and the second returns 3. The second answer is exactly the exponent just computed. For valid inputs there is nothing left to look up.

## [00:13:40](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=820) · Can an if chain benefit too?

- In the Q&amp;A, Kastl explains that GCC can turn some chains of conditions into switches internally.
- The exponent transformation shown here is specific to base two. The talk did not extend it to arbitrary geometric sequences.

<a id="c11"></a>

## [00:15:00](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4#t=900) · Revisiting jump tables in the Q&amp;A

![Kastl returns to the jump table slide.](assets/0028.webp)

00:16:47 · Kastl returns to the jump table slide.

- An attendee questions the real cost of indirect jumps. Kastl acknowledges that GCC can choose a comparison tree even when a jump table is possible.
- The talk presents no controlled measurements that establish a universal winner.

[Video frames · FOSDEM 2025](https://video.fosdem.org/2025/k3201/fosdem-2025-4547-optimizing-switch-statements-overview-and-what-s-new.mp4) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/)
