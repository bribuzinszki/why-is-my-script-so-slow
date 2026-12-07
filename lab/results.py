"""Saving fetched boards to results.json, and checking the file."""
import json
import os
import threading
import time
from pathlib import Path

from lab.data import NUM_BOARDS, POSTINGS_PER_BOARD

RESULTS_FILE = Path(__file__).resolve().parent.parent / "results.json"


def _write(data):
    # Write to a temporary file, then swap it in, so nobody ever reads a
    # half-written file.
    tmp = RESULTS_FILE.with_name(f"results.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True))
    os.replace(tmp, RESULTS_FILE)


def _read():
    if not RESULTS_FILE.exists():
        return {}
    return json.loads(RESULTS_FILE.read_text())


def clear():
    if RESULTS_FILE.exists():
        RESULTS_FILE.unlink()


def save_all(boards):
    """The safe way: one write, from one place, after all workers are done."""
    _write({board["id"]: board for board in boards})


def save_board_naive(board):
    """The risky way: every worker reads the file, adds its board, writes it back.

    Two workers that read at the same moment both miss each other's board,
    and the one that writes last wins. The short pause stands in for a slow
    disk: it makes a gap that's always there easy to see on every run.
    """
    data = _read()
    data[board["id"]] = board
    time.sleep(0.01)
    _write(data)


def check():
    """Return a list of problems with results.json. Empty means all good."""
    if not RESULTS_FILE.exists():
        return ["results.json doesn't exist yet. Run a step script first."]
    data = _read()
    problems = []
    if len(data) != NUM_BOARDS:
        missing = sorted({f"b{i:02d}" for i in range(1, NUM_BOARDS + 1)} - set(data))
        problems.append(f"Expected {NUM_BOARDS} boards, found {len(data)}. Missing: {', '.join(missing)}")
    ids = [p["id"] for board in data.values() for p in board["postings"]]
    expected = NUM_BOARDS * POSTINGS_PER_BOARD
    if len(ids) != expected:
        problems.append(f"Expected {expected:,} postings, found {len(ids):,}.")
    duplicates = len(ids) - len(set(ids))
    if duplicates:
        problems.append(f"Found {duplicates} duplicate postings.")
    return problems
