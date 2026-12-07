"""Step 4a: try threads on the computing part.

Threads made fetching much faster. So why not score with threads too?

This script scores the same postings twice: one at a time, then with 8
threads. Compare the two lines.

Spoiler: on standard Python, threads don't help here. Only one thread can
run Python code at a time (a lock called the GIL). That's fine while
threads are waiting, because a waiting thread lets go of the lock. But
scoring never waits, so the threads just take turns.

Fetching reuses step 3's threaded code.

    python step4a_score_threads.py
"""
from concurrent.futures import ThreadPoolExecutor

from lab import server
from lab.client import list_boards
from lab.scoring import score_posting
from lab.timing import gil_enabled, measure
from step3_threads import fetch_all

WORKERS = 8


def main():
    server.ensure_running()
    print("Reading the job boards with threads (as in step 3)...")
    fetched = fetch_all(list_boards())
    postings = [p for board in fetched for p in board["postings"]]

    print(f"Scoring {len(postings):,} postings, one at a time...")
    with measure("One at a time", diagnose=True) as alone:
        scores_alone = [score_posting(p) for p in postings]

    print(f"Scoring them again with {WORKERS} threads...")
    with measure(f"{WORKERS} threads", diagnose=True) as threaded:
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            scores_threaded = list(pool.map(score_posting, postings))

    assert scores_threaded == scores_alone, "threads changed the results!"
    print(f"Speed-up from threads: {alone.seconds / threaded.seconds:.1f}x")

    if not gil_enabled():
        print("\nNote: you're on a free-threaded Python build (no GIL), so threads")
        print("can compute side by side here. On standard Python they can't.")


if __name__ == "__main__":
    main()
