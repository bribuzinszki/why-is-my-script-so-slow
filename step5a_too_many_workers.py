"""Step 5a: break it with too many workers.

If 8 threads are fast, 50 must be faster? This script fetches every board
with 50 threads, and with no retries, the way a quick fix often looks.

Watch how many boards come back with "429 Too Many Requests". The fake
server only serves 10 requests at once. Real sites do the same, and some
block you for a while if you keep pushing.

The fix is step 3: a modest number of workers, and waiting as the site
asks (Retry-After) before trying again.

    python step5a_too_many_workers.py
"""
from concurrent.futures import ThreadPoolExecutor, as_completed

from lab import server
from lab.client import TooManyRequests, fetch_board, list_boards
from lab.server import MAX_AT_ONCE
from lab.timing import measure

WORKERS = 50


def main():
    server.ensure_running()
    boards = list_boards()

    print(f"Reading {len(boards)} job boards with {WORKERS} threads, no retries...")
    ok, refused = [], []
    with measure("Fetching"):
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(fetch_board, b["id"]): b["id"] for b in boards}
            for future in as_completed(futures):
                try:
                    ok.append(future.result())
                except TooManyRequests:
                    refused.append(futures[future])

    print(f"Got {len(ok)} boards. {len(refused)} said 429 Too Many Requests:")
    print("  " + ", ".join(sorted(refused)) if refused else "  none")
    print(f"\nThe server serves {MAX_AT_ONCE} requests at once. Everything above that was turned away.")
    print("Fast, but incomplete: a script that silently skips these would give you wrong results.")


if __name__ == "__main__":
    main()
