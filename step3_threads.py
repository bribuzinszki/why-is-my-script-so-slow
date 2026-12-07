"""Step 3: threads for waiting.

Fetching was slow because the script sat idle while each board answered.
Threads fix that: while one worker waits for a board, the others send
their requests, so the waiting overlaps.

What changed from step 1 (only the fetching part):

1. A pool of 8 workers fetches the boards. 8, not 100: real sites limit
   how much you may ask at once (step 5a shows what happens otherwise).
2. fetch_politely instead of fetch_board: if a site says "429, slow down",
   the worker waits as told and tries again.
3. Workers only fetch. The main thread collects the results and saves
   them once, at the end, so no two workers ever write the same file
   (step 5b shows why).
4. Boards finish in whatever order they finish. We sort before saving.

Scoring is still one at a time. That's step 4.

    python step3_threads.py
"""
from concurrent.futures import ThreadPoolExecutor, as_completed

from lab import server
from lab.client import fetch_politely, list_boards
from lab.results import save_all
from lab.scoring import print_top, score_posting
from lab.timing import measure

WORKERS = 8


def fetch_all(boards):
    fetched = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(fetch_politely, board["id"]) for board in boards]
        for future in as_completed(futures):  # in the order they finish
            fetched.append(future.result())
    fetched.sort(key=lambda board: board["id"])  # back in a fixed order
    return fetched


def main():
    server.ensure_running()
    boards = list_boards()

    print(f"Reading {len(boards)} job boards with {WORKERS} threads...")
    with measure("Fetching", diagnose=True):
        fetched = fetch_all(boards)

    postings = [p for board in fetched for p in board["postings"]]
    print(f"Scoring {len(postings):,} postings, one at a time...")
    with measure("Scoring", diagnose=True):
        scores = [score_posting(p) for p in postings]

    save_all(fetched)
    print_top(postings, scores)


if __name__ == "__main__":
    main()
