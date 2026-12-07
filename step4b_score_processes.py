"""Step 4b: processes for computing.

A process is a separate copy of Python with its own lock, so several
processes really do compute side by side, one per processor core.

What changed from step 3 (only the scoring part):

1. ProcessPoolExecutor instead of a plain loop. By default it starts one
   worker per core.
2. chunksize=50: each worker gets postings in batches of 50. Sending work
   to another process costs a little, so batches beat one at a time.
3. Everything that starts processes sits under
   `if __name__ == "__main__":`. On Mac and Windows each worker starts by
   re-running this file from the top. Without the guard, every worker
   would try to start its own workers. Step 5c shows the crash.

This is the fast version: threads for waiting, processes for computing.

    python step4b_score_processes.py
"""
from concurrent.futures import ProcessPoolExecutor

from lab import server
from lab.client import list_boards
from lab.results import save_all
from lab.scoring import print_top, score_posting
from lab.timing import measure
from step3_threads import WORKERS, fetch_all


def main():
    server.ensure_running()
    boards = list_boards()

    print(f"Reading {len(boards)} job boards with {WORKERS} threads...")
    with measure("Fetching", diagnose=True):
        fetched = fetch_all(boards)

    postings = [p for board in fetched for p in board["postings"]]
    print(f"Scoring {len(postings):,} postings with processes...")
    # No diagnose here: CPU time only counts this process, and the work
    # happens in the worker processes.
    with measure("Scoring"):
        with ProcessPoolExecutor() as pool:
            scores = list(pool.map(score_posting, postings, chunksize=50))

    save_all(fetched)
    print_top(postings, scores)


if __name__ == "__main__":
    main()
