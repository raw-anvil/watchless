"""Small, inspectable reference benchmark for the D2 talk. Times are seconds."""

import json
import sys
from pathlib import Path
from statistics import mean

# Reference moments from the recording, with distinctive terms in either language.
MOMENTS = [
    (508, "mariadb"),
    (1048, "병합|merge"),
    (1149, "10분|ten minutes"),
    (1361, "gorm"),
    (1444, "glide"),
    (1550, "jenkins"),
    (2168, "go fmt"),
    (2221, "goarch"),
    (2368, "quack"),
    (2446, "고루틴|goroutine"),
    (2511, "gorilla"),
    (2657, "kubernetes"),
    (2946, "3일|three days"),
    (3001, "93%"),
    (3134, "질의응답|q&a"),
]


def score(chapters):
    errors, seen = [], set()
    rows = []
    for c in chapters:
        text = " ".join(
            [
                c["title"],
                c.get("caption", ""),
                c.get("summary", ""),
                *c.get("points", []),
            ]
        ).casefold()
        rows.append((c["start"], text))
        seen.add(" ".join(text.split()))
    for second, aliases in MOMENTS:
        distances = [
            abs(t - second)
            for t, text in rows
            if any(a in text for a in aliases.split("|"))
        ]
        if distances and min(distances) <= 90:
            errors.append(min(distances))
    return {
        "missed": len(MOMENTS) - len(errors),
        "within_15s": sum(e <= 15 for e in errors),
        "mean_error_s": round(mean(errors), 1) if errors else None,
        "duplicate_rate": 1 - len(seen) / len(rows) if rows else 0,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1:
        segments = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(
            "Transcript",
            score([{"start": s["start"], "title": s["text"]} for s in segments]),
        )
    for file in sorted(
        (Path(__file__).resolve().parents[1] / "examples/d2-go").glob("chapters*.json")
    ):
        print(file.name, score(json.loads(file.read_text())["chapters"]))
