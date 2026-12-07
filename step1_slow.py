"""Step 1: the slow script.

This is how a first version usually looks: ask each job board for its
postings, one after the other, then score every posting, one after the
other, then save.

Run it and look at the two lines the stopwatch prints. Don't fix anything
yet. Just notice which part is slow, and what the CPU was doing meanwhile.

    python step1_slow.py
"""
from lab import server
from lab.client import fetch_board, list_boards
from lab.results import save_all
from lab.scoring import print_top, score_posting
from lab.timing import measure


def main():
    server.ensure_running()
    boards = list_boards()

    print(f"Reading {len(boards)} job boards, one at a time...")
    fetched = []
    with measure("Fetching", diagnose=True):
        for board in boards:
            fetched.append(fetch_board(board["id"]))

    postings = [p for board in fetched for p in board["postings"]]
    print(f"Scoring {len(postings):,} postings, one at a time...")
    with measure("Scoring", diagnose=True):
        scores = [score_posting(p) for p in postings]

    save_all(fetched)
    print_top(postings, scores)


if __name__ == "__main__":
    main()
