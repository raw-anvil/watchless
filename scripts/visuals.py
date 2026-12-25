"""Compare only small previews. Encode full images only for selected frames."""

import av
import numpy as np
from PIL import Image, ImageDraw
from report import stamp


def save_frame(frame, path):
    scale = min(1, 1600 / frame.width, 1200 / frame.height)
    width = max(1, round(frame.width * scale))
    height = max(1, round(frame.height * scale))
    frame.reformat(width=width, height=height, format="rgb24").to_image().save(
        path, quality=88
    )


def changed(current, previous, mode):
    diff = np.abs(current - previous)
    if mode == "code":
        # A text edit may affect only a few pixels of the entire screen.
        tiles = diff.reshape(9, 6, 12, 8, 3).mean(axis=(1, 3, 4))
        return tiles.max() >= 14 or diff.mean() >= 2
    return diff.mean() >= {"auto": 3, "slides": 2, "demo": 1.5}[mode]


def frames(video, out, step, mode="auto"):
    (out / "assets").mkdir()
    picks = []
    last = selected = None
    next_tick = end = 0
    selected_tick = None
    with av.open(str(video)) as container:
        if not container.streams.video:
            raise ValueError("The source has no video track")
        stream = container.streams.video[0]
        stream.thread_count = 4
        stream.thread_type = "AUTO"
        origin = (container.start_time or 0) / av.time_base
        frame_duration = 1 / float(stream.average_rate or 25)
        for frame in container.decode(stream):
            if frame.time is None:
                continue
            t = max(0, float(frame.time) - origin)
            end = t
            # Anchor samples to the recording so fractional frame rates don't drift.
            tick = int((t + 0.001) / step)
            if tick < next_tick:
                continue
            next_tick = tick + 1
            thumb = (
                frame.reformat(width=96, height=54, format="rgb24")
                .to_ndarray()
                .astype(np.int16)
            )
            moving = last is not None and np.abs(thumb - last).mean() > 12
            last = thumb
            if thumb.std() < 5:
                continue
            if selected is not None:
                age = t - picks[-1]["time"]
                if tick - selected_tick < 2 or (
                    moving and age < (2 if mode == "demo" else 8)
                ):
                    continue
                if not changed(thumb, selected, mode):
                    continue
            selected_tick = tick
            selected = thumb
            idx = len(picks) + 1
            name = f"assets/{idx:04d}.webp"
            save_frame(frame, out / name)
            picks.append({"id": idx, "time": round(t, 2), "file": name})
    if not picks:
        raise ValueError("No readable frames found. Try a smaller --step.")
    contact_sheets(out, picks)
    return picks, round(end + frame_duration, 2)


def sheet_batches(out, picks):
    for index, offset in enumerate(range(0, len(picks), 12), 1):
        yield out / f"sheet-{index:03d}.jpg", picks[offset : offset + 12]


def contact_sheets(out, picks):
    for path, batch in sheet_batches(out, picks):
        sheet = Image.new("RGB", (960, 212 * ((len(batch) + 2) // 3)), "#111827")
        draw = ImageDraw.Draw(sheet)
        for i, f in enumerate(batch):
            with Image.open(out / f["file"]) as im:
                im.thumbnail((314, 176))
                x, y = i % 3 * 320, i // 3 * 212
                sheet.paste(im, (x + 3, y))
                draw.text(
                    (x + 5, y + 180),
                    f"#{f['id']}   {stamp(f['time'])}",
                    fill="white",
                    font_size=17,
                )
        sheet.save(path, quality=87)
