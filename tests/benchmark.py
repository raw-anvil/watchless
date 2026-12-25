"""Benchmark local frame selection and print the timestamps for quality checks."""

import argparse
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from visuals import frames


def measure(path):
    samples = []
    for _ in range(3):
        with tempfile.TemporaryDirectory() as temp:
            t = time.perf_counter()
            picks, _ = frames(path, Path(temp), 1)
            samples.append(time.perf_counter() - t)
    print(
        path.name,
        "median seconds:",
        round(statistics.median(samples), 3),
        "frames:",
        [p["time"] for p in picks],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    for video in parser.parse_args().files:
        measure(video)
    if sys.platform != "win32":
        import resource

        scale = 1024**2 if sys.platform == "darwin" else 1024
        print(
            "Peak process RSS in MiB:",
            round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / scale),
        )
