"""Small helpers shared by the Week 5 to 8 notebooks."""
import csv
import math
import threading
import time

GAP = 4.6   # seconds between calls, because the free tier limits calls per minute
_turn, _next_start = threading.Lock(), [0.0]


def pace():
    with _turn:
        wait = _next_start[0] - time.monotonic()
        _next_start[0] = max(time.monotonic(), _next_start[0]) + GAP
    time.sleep(max(0, wait))


def save(rows, path):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def load(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def p90(values):
    """90th percentile, nearest rank."""
    values = sorted(values)
    return values[math.ceil(0.9 * len(values)) - 1]


def ask_upload(name, url):
    """In Colab, asks for the PDF when the KESUMA portal cannot be reached."""
    try:
        from google.colab import files
    except ImportError:
        return None
    print("Upload", name, "from", url)
    return next(iter(files.upload().values()), None)
