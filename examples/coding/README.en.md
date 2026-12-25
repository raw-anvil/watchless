# Count only paid orders

A JavaScript walkthrough with synthetic narration. Three input rows yield two paid orders. The IDs help verify that the filter kept the right pair.

## [00:00:00](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=0) · Check the input

![Order 102 is marked cancelled.](assets/0001.webp)

00:00:00 · Order 102 is marked cancelled.

- Counting all three rows would overstate paid orders by one.

<details><summary>Transcript</summary>

00:00:00 The order file has three rows.

00:00:02 One order was cancelled.

</details>

## [00:00:08](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=8) · Filter on status

![A JavaScript callback compares order.status with 'paid'.](assets/0002.webp)

00:00:08 · A JavaScript callback compares order.status with 'paid'.

- Keep the matching objects before reading the array length.

<details><summary>Transcript</summary>

00:00:08 Filter the orders by status.

00:00:10 Keep only paid orders.

</details>

## [00:00:16](https://raw-anvil.github.io/watchless/examples/coding/talk.mp4#t=16) · Verify the result

![The terminal example lists 101 and 103.](assets/0003.webp)

00:00:16 · The terminal example lists 101 and 103.

- The count is two. Check the IDs too, since two incorrect rows could produce the same count.

<details><summary>Transcript</summary>

00:00:16 Account is two.

00:00:17 Check the order numbers as well.

</details>
