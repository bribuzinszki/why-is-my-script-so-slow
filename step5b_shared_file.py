"""Step 5b: break it with a shared file.

A common way to "save as you go": every worker opens results.json, adds
its board, and writes the file back. It looks harmless. Each worker does
the right thing on its own.

But when two workers read the file at the same moment, each adds its own
board to its own copy, and the one that writes last wins. The other board
is gone, and nothing tells you.

Run it, then run `python check.py` and count what's missing. Run it again:
the missing boards change, which is what makes this bug so hard to catch.

The fix is step 3: workers hand their results back, and one place saves
once at the end. (A lock around the read-and-write also works, but then
the workers queue up for the file one by one.)

    python step5b_shared_file.py
    python check.py
"""
from concurrent.futures import ThreadPoolExecutor, as_completed

from lab import server
from lab.client import fetch_politely, list_boards
from lab.results import check, clear, save_board_naive
from step3_threads import WORKERS


def fetch_and_save(board_id):
    board = fetch_politely(board_id)
    save_board_naive(board)  # every worker writes the same file


def main():
    server.ensure_running()
    clear()
    boards = list_boards()

    print(f"Reading {len(boards)} job boards with {WORKERS} threads, each saving as it goes...")
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(fetch_and_save, b["id"]) for b in boards]):
            future.result()

    print("Every worker finished without an error.")
    problems = check()
    print("\nWhat check.py will tell you:")
    for problem in problems or ["All good this time. Run it again: the gap is still there."]:
        print("  " + problem)


if __name__ == "__main__":
    main()
