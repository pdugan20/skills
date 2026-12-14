"""Measure how much of each score's paint time has more than one paint contact active."""

import json
import sys
from itertools import pairwise
from pathlib import Path


def paint_intervals(score: dict) -> list[tuple[float, float]]:
    return [(contact["start"], contact["end"]) for contact in score["contacts"] if contact["kind"] == "paint"]


def measure(intervals: list[tuple[float, float]]) -> dict[str, float]:
    edges = sorted({time for interval in intervals for time in interval})
    active = concurrent = 0.0
    most = 0
    for start, end in pairwise(edges):
        middle = (start + end) / 2
        count = sum(begin <= middle < finish for begin, finish in intervals)
        most = max(most, count)
        if count >= 1:
            active += end - start
        if count >= 2:
            concurrent += end - start
    return {
        "paint_seconds": active,
        "concurrent_seconds": concurrent,
        "concurrent_share": concurrent / active if active else 0.0,
        "most_at_once": most,
        "sum_of_paint_durations": sum(end - start for start, end in intervals),
    }


def main(paths: list[str]) -> None:
    for path in paths:
        score = json.loads(Path(path).read_text())
        result = measure(paint_intervals(score))
        print(
            f"{Path(path).name}: duration {score['duration']:.2f} s, "
            f"paint active {result['paint_seconds']:.2f} s, "
            f"two or more paint contacts {result['concurrent_seconds']:.2f} s "
            f"({result['concurrent_share']:.0%}), most at once {result['most_at_once']}, "
            f"paint durations add up to {result['sum_of_paint_durations']:.2f} s"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
