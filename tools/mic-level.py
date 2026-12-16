#!/usr/bin/env python3
"""Explicit, local 3-second level test. No audio is saved or sent."""
import array
import math
import signal
import subprocess
import sys
from piano_mic import SOURCE


def timeout(*_):
    raise TimeoutError("Timed out waiting for audio")


def main():
    state = subprocess.run(["wpctl", "inspect", "@DEFAULT_AUDIO_SOURCE@"],
                           capture_output=True, text=True, timeout=5)
    if state.returncode or SOURCE not in state.stdout:
        sys.exit("Select the internal HiFi microphone first.")
    print("Measuring both internal channels for 3 seconds.", flush=True)
    peaks = [0, 0]
    signal.signal(signal.SIGALRM, timeout)
    p = subprocess.Popen(["pw-record", "--target", SOURCE, "--raw", "--rate=48000",
                          "--channels=2", "--format=s16", "-"], stdout=subprocess.PIPE)
    try:
        signal.alarm(9)
        for i in range(30):
            raw = p.stdout.read(19200)
            if len(raw) != 19200:
                sys.exit("Input stream stopped early.")
            if i < 3:
                continue
            samples = array.array("h", raw)
            for ch in range(2):
                peaks[ch] = max(peaks[ch], max(map(abs, samples[ch::2])))
    finally:
        signal.alarm(0)
        p.terminate()
        try:
            p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
    for i, v in enumerate(peaks, 1):
        print("Channel", i, f"{20*math.log10(v/32768):.1f} dBFS" if v else "silent")
    if not all(peaks):
        sys.exit(1)


if __name__ == "__main__":
    main()
