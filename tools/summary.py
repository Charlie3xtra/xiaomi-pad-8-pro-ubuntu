#!/usr/bin/env python3
"""Recompute descriptive statistics from the public sample and device telemetry."""
import csv
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    cpu = rows("cpu-samples.csv")
    for device in dict.fromkeys(r["Device"] for r in cpu):
        group = [r for r in cpu if r["Device"] == device]
        scores = [median(int(r[k]) for r in group) for k in ("SingleCore", "MultiCore")]
        print(device, "n =", len(group), "single / multi =", *scores)
    gpu = rows("gpu-telemetry.csv")
    for test in dict.fromkeys(r["Test"] for r in gpu):
        group = [r for r in gpu if r["Test"] == test]
        freq = [int(r["Hz"]) for r in group]
        print(test, "peak MHz =", max(freq) / 1e6, "peak samples =", freq.count(max(freq)),
              "/", len(freq), "peak GPU C =", max(int(r["GPU_mC"]) for r in group) / 1000)
